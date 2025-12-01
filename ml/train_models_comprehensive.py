"""
Comprehensive ML Training Module for VAPT Framework
Trains 4 separate specialized models:
1. breach_probability (Regression)
2. attack_type_prediction (Multiclass Classification)
3. compromise_impact_score (Regression)
4. future_vulnerability_forecast (Regression)
"""

import os
import sys
import numpy as np
import json
from datetime import datetime
from joblib import dump, load
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    classification_report, confusion_matrix, f1_score,
    mean_absolute_error, mean_squared_error, r2_score
)

# Add parent directory to path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from ml.feature_engineering import load_and_prepare_dataset, FeatureEngineer

# Try to import XGBoost, fall back to RandomForest if not available
try:
    from xgboost import XGBRegressor, XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    print("[WARNING] XGBoost not available. Using RandomForest instead.")
    XGBOOST_AVAILABLE = False


class VAPTModelTrainer:
    """
    Comprehensive model training for VAPT framework
    """
    
    def __init__(self, models_dir='ml/models'):
        self.models_dir = models_dir
        os.makedirs(models_dir, exist_ok=True)
        
        self.models = {}
        self.metrics = {}
        self.feature_engineer = FeatureEngineer()
    
    def train_all_models(self, X, y, test_size=0.2, random_state=42):
        """
        Train all 4 ML models
        
        Args:
            X: Feature matrix (n_samples, 29)
            y: Dict with all target variables
            test_size: Test split ratio
            random_state: Random seed
        
        Returns:
            Dict with trained models and metrics
        """
        print("=" * 70)
        print("TRAINING ALL ML MODELS FOR VAPT FRAMEWORK")
        print("=" * 70)
        print(f"Dataset size: {X.shape[0]} samples, {X.shape[1]} features")
        print(f"Test split: {test_size * 100:.0f}%")
        print(f"Random state: {random_state}")
        print()
        
        # Train Model 1: breach_probability
        print("▶ Training Model 1: breach_probability (Regression)")
        print("-" * 70)
        self.models['breach_probability'] = self._train_breach_probability(
            X, y['breach_probability'], test_size, random_state
        )
        print()
        
        # Train Model 2: attack_type_prediction
        print("▶ Training Model 2: attack_type_prediction (Classification)")
        print("-" * 70)
        self.models['attack_type'] = self._train_attack_type(
            X, y['attack_type'], test_size, random_state
        )
        print()
        
        # Train Model 3: compromise_impact_score
        print("▶ Training Model 3: compromise_impact_score (Regression)")
        print("-" * 70)
        self.models['impact_score'] = self._train_impact_score(
            X, y['impact_score'], test_size, random_state
        )
        print()
        
        # Train Model 4: future_vulnerability_forecast
        print("▶ Training Model 4: future_vulnerability_forecast (Regression)")
        print("-" * 70)
        self.models['future_vulns'] = self._train_future_vulns(
            X, y['future_vulns'], test_size, random_state
        )
        print()
        
        # Save all models
        self._save_all_models()
        
        # Generate summary report
        self._print_summary_report()
        
        return self.models, self.metrics
    
    def _train_breach_probability(self, X, y, test_size, random_state):
        """
        Model 1: Breach Probability (Regression)
        Predicts probability of breach in next 30 days
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        if XGBOOST_AVAILABLE:
            model = XGBRegressor(
                objective='reg:squarederror',
                eval_metric='rmse',
                max_depth=6,
                learning_rate=0.05,
                n_estimators=200,
                random_state=random_state,
                n_jobs=-1
            )
        else:
            model = RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                random_state=random_state,
                n_jobs=-1
            )
        
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Clip predictions to [0, 1]
        y_pred = np.clip(y_pred, 0.0, 1.0)
        
        # Metrics
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        self.metrics['breach_probability'] = {
            'mae': float(mae),
            'rmse': float(rmse),
            'r2': float(r2),
            'target': 'continuous [0.0, 1.0]'
        }
        
        print(f"  MAE:  {mae:.4f}")
        print(f"  RMSE: {rmse:.4f}")
        print(f"  R²:   {r2:.4f}")
        print(f"  ✓ Target: MAE < 0.10, RMSE < 0.15, R² > 0.80")
        
        return model
    
    def _train_attack_type(self, X, y, test_size, random_state):
        """
        Model 2: Attack Type Prediction (Multiclass Classification)
        Predicts most likely attack vector
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        if XGBOOST_AVAILABLE:
            model = XGBClassifier(
                objective='multi:softmax',
                num_class=len(np.unique(y)),
                max_depth=8,
                learning_rate=0.05,
                n_estimators=200,
                random_state=random_state,
                n_jobs=-1
            )
        else:
            model = RandomForestClassifier(
                n_estimators=300,
                max_depth=12,
                class_weight='balanced',
                random_state=random_state,
                n_jobs=-1
            )
        
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Metrics
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        self.metrics['attack_type'] = {
            'f1_score': float(f1),
            'classes': list(np.unique(y)),
            'n_classes': len(np.unique(y)),
            'target': 'multiclass'
        }
        
        print(f"  F1-Score (weighted): {f1:.4f}")
        print(f"  Classes: {list(np.unique(y))}")
        print(f"  ✓ Target: F1 > 0.85")
        print("\n  Classification Report:")
        print(classification_report(y_test, y_pred, zero_division=0))
        
        return model
    
    def _train_impact_score(self, X, y, test_size, random_state):
        """
        Model 3: Compromise Impact Score (Regression)
        Predicts business impact severity (0-100)
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        if XGBOOST_AVAILABLE:
            model = XGBRegressor(
                objective='reg:squarederror',
                eval_metric='mae',
                max_depth=8,
                learning_rate=0.03,
                n_estimators=200,
                random_state=random_state,
                n_jobs=-1
            )
        else:
            model = RandomForestRegressor(
                n_estimators=200,
                max_depth=12,
                random_state=random_state,
                n_jobs=-1
            )
        
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Clip predictions to [0, 100]
        y_pred = np.clip(y_pred, 0.0, 100.0)
        
        # Metrics
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        self.metrics['impact_score'] = {
            'mae': float(mae),
            'rmse': float(rmse),
            'r2': float(r2),
            'target': 'continuous [0, 100]'
        }
        
        print(f"  MAE:  {mae:.2f}")
        print(f"  RMSE: {rmse:.2f}")
        print(f"  R²:   {r2:.4f}")
        print(f"  ✓ Target: MAE < 10.0, RMSE < 15.0")
        
        return model
    
    def _train_future_vulns(self, X, y, test_size, random_state):
        """
        Model 4: Future Vulnerability Forecast (Regression)
        Predicts expected CVE count in next 90 days
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        if XGBOOST_AVAILABLE:
            model = XGBRegressor(
                objective='count:poisson',  # Better for count data
                max_depth=6,
                learning_rate=0.05,
                n_estimators=200,
                random_state=random_state,
                n_jobs=-1
            )
        else:
            model = RandomForestRegressor(
                n_estimators=200,
                max_depth=10,
                random_state=random_state,
                n_jobs=-1
            )
        
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred = model.predict(X_test)
        
        # Round to integers and clip at 0
        y_pred = np.maximum(np.round(y_pred), 0)
        
        # Metrics
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        
        # MAPE (handle division by zero)
        mape = np.mean(np.abs((y_test - y_pred) / np.maximum(y_test, 1))) * 100
        
        self.metrics['future_vulns'] = {
            'mae': float(mae),
            'rmse': float(rmse),
            'mape': float(mape),
            'target': 'integer count'
        }
        
        print(f"  MAE:  {mae:.2f}")
        print(f"  RMSE: {rmse:.2f}")
        print(f"  MAPE: {mape:.2f}%")
        print(f"  ✓ Target: MAE < 5.0, MAPE < 20%")
        
        return model
    
    def _save_all_models(self):
        """Save all trained models to disk"""
        print("=" * 70)
        print("SAVING MODELS")
        print("=" * 70)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        version = "v2_0"
        
        for model_name, model in self.models.items():
            filename = f"{model_name}_{version}.pkl"
            filepath = os.path.join(self.models_dir, filename)
            dump(model, filepath)
            print(f"  ✓ Saved: {filepath}")
        
        # Save feature engineer
        fe_path = os.path.join(self.models_dir, f"feature_engineer_{version}.pkl")
        dump(self.feature_engineer, fe_path)
        print(f"  ✓ Saved: {fe_path}")
        
        # Save metadata
        metadata = {
            'version': version,
            'timestamp': timestamp,
            'models': list(self.models.keys()),
            'metrics': self.metrics,
            'feature_names': self.feature_engineer.feature_names,
            'xgboost_used': XGBOOST_AVAILABLE
        }
        
        metadata_path = os.path.join(self.models_dir, f"model_metadata_{version}.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        print(f"  ✓ Saved: {metadata_path}")
        
        print()
    
    def _print_summary_report(self):
        """Print comprehensive summary report"""
        print("=" * 70)
        print("TRAINING SUMMARY REPORT")
        print("=" * 70)
        print()
        print("Model Performance:")
        print("-" * 70)
        
        for model_name, metrics in self.metrics.items():
            print(f"\n{model_name}:")
            for metric_name, value in metrics.items():
                if isinstance(value, float):
                    print(f"  {metric_name:20s}: {value:.4f}")
                else:
                    print(f"  {metric_name:20s}: {value}")
        
        print()
        print("=" * 70)
        print("✓ All models trained successfully!")
        print("=" * 70)
        print()


def main():
    """Main training pipeline"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Train VAPT ML Models')
    parser.add_argument('--dataset', type=str, default='dataset.csv',
                       help='Path to dataset CSV file')
    parser.add_argument('--test-size', type=float, default=0.2,
                       help='Test split ratio (default: 0.2)')
    parser.add_argument('--random-state', type=int, default=42,
                       help='Random seed (default: 42)')
    
    args = parser.parse_args()
    
    # Check if dataset exists
    if not os.path.exists(args.dataset):
        print(f"[ERROR] Dataset not found: {args.dataset}")
        print(f"Please provide a valid path to dataset.csv")
        sys.exit(1)
    
    print(f"Loading dataset: {args.dataset}")
    print()
    
    # Load and prepare dataset
    X, y, metadata = load_and_prepare_dataset(args.dataset)
    
    print(f"Dataset loaded successfully!")
    print(f"  Samples: {X.shape[0]}")
    print(f"  Features: {X.shape[1]}")
    print()
    
    # Train models
    trainer = VAPTModelTrainer()
    models, metrics = trainer.train_all_models(
        X, y, 
        test_size=args.test_size,
        random_state=args.random_state
    )
    
    print("Training complete!")
    print()
    print("Next steps:")
    print("  1. Test models with: python ml/test_models.py")
    print("  2. Run predictions: python ml/ml_engine.py")
    print("  3. Start dashboard: streamlit run dashboard/app.py")
    print()


if __name__ == "__main__":
    main()
