"""
Feature Engineering Module for VAPT Framework
Extracts 29 features (20 key predictive + 9 supporting) from raw data
"""

import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple
from sklearn.preprocessing import LabelEncoder, StandardScaler
import json


class FeatureEngineer:
    """
    Comprehensive feature engineering for ML-driven VAPT
    """
    
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_names = self._get_feature_names()
    
    def _get_feature_names(self) -> List[str]:
        """Return ordered list of all 29 features"""
        return [
            # Key Predictive Features (20)
            'open_ports_count',
            'known_cve_count',
            'cvss_max_score',
            'exploit_available_count',
            'default_password_status',
            'weak_password_detected',
            'encryption_enabled',
            'external_access',
            'firmware_age_days',
            'patch_delay_days',
            'insecure_services_count',
            'traffic_volume_mbps',
            'connection_count',
            'anomaly_score',
            'protocol_risk_score',
            'geographic_risk_factor',
            'device_exposure_hours',
            'failed_auth_attempts',
            'config_hardening_score',
            'vendor_security_rating',
            # Supporting Features (9)
            'manufacturer_encoded',
            'model_encoded',
            'os_type_encoded',
            'protocol_type_encoded',
            'region_encoded',
            'device_type_encoded',
            'scan_source_encoded',
            'external_ip_detected_encoded',
            'patch_status_encoded'
        ]
    
    def extract_features_from_dataset(self, df: pd.DataFrame) -> Tuple[np.ndarray, Dict]:
        """
        Extract all 29 features from the training dataset CSV
        
        Args:
            df: DataFrame loaded from dataset.csv
        
        Returns:
            features: numpy array of shape (n_samples, 29)
            metadata: dict with encoding mappings
        """
        features_dict = {}
        
        # Feature 1: open_ports_count (already in dataset)
        features_dict['open_ports_count'] = df['open_ports_count'].fillna(0).values
        
        # Feature 2: known_cve_count (already in dataset)
        features_dict['known_cve_count'] = df['known_cve_count'].fillna(0).values
        
        # Feature 3: cvss_max_score (derive from risk_level or set default)
        # For training, we'll use risk_level as proxy
        risk_to_cvss = {'': 0.0, 'LOW': 3.0, 'MEDIUM': 6.0, 'HIGH': 8.5, 'CRITICAL': 9.8}
        features_dict['cvss_max_score'] = df['risk_level'].map(risk_to_cvss).fillna(0.0).values
        
        # Feature 4: exploit_available_count (simulate from CVE count)
        # Assume 30% of CVEs have exploits
        features_dict['exploit_available_count'] = (df['known_cve_count'] * 0.3).astype(int).values
        
        # Feature 5: default_password_status
        # Map: 'unknown'=0, 'FALSE'=0, 'TRUE'=1
        features_dict['default_password_status'] = df['default_password_status'].map(
            {'unknown': 0, 'FALSE': 0, 'TRUE': 1}
        ).fillna(0).values
        
        # Feature 6: weak_password_detected
        features_dict['weak_password_detected'] = df['weak_password_detected'].fillna(False).astype(int).values
        
        # Feature 7: encryption_enabled
        # Infer from protocol: HTTPS/RTSPS = encrypted
        features_dict['encryption_enabled'] = df['encryption_enabled'].map(
            {'': 0, 'TRUE': 1, 'FALSE': 0}
        ).fillna(0).values
        
        # Feature 8: external_access
        features_dict['external_access'] = df['external_access'].fillna(False).astype(int).values
        
        # Feature 9: firmware_age_days (simulate: random 0-1825)
        # In production, calculate from firmware version date
        np.random.seed(42)
        features_dict['firmware_age_days'] = np.random.randint(0, 1825, size=len(df))
        
        # Feature 10: patch_delay_days (simulate from firmware age)
        features_dict['patch_delay_days'] = (features_dict['firmware_age_days'] * 0.5).astype(int)
        
        # Feature 11: insecure_services_count (already in dataset)
        features_dict['insecure_services_count'] = df['insecure_services_count'].fillna(0).values
        
        # Feature 12: traffic_volume_mbps (simulate: 0.1 to 100.0)
        features_dict['traffic_volume_mbps'] = np.random.uniform(0.1, 100.0, size=len(df))
        
        # Feature 13: connection_count (simulate: 1 to 500)
        features_dict['connection_count'] = np.random.randint(1, 500, size=len(df))
        
        # Feature 14: anomaly_score (simulate based on risk)
        risk_to_anomaly = {'': 0.1, 'LOW': 0.2, 'MEDIUM': 0.5, 'HIGH': 0.75, 'CRITICAL': 0.9}
        features_dict['anomaly_score'] = df['risk_level'].map(risk_to_anomaly).fillna(0.1).values
        
        # Feature 15: protocol_risk_score (calculate from protocol_type)
        protocol_risk_map = {
            'RTSP': 5.5,
            'HTTP': 4.0,
            'HTTPS': 2.0,
            'ONVIF': 3.5,
            'unknown': 3.0
        }
        features_dict['protocol_risk_score'] = df['protocol_type'].map(protocol_risk_map).fillna(3.0).values
        
        # Feature 16: geographic_risk_factor (0.0-1.0 based on region)
        # High-risk regions get higher scores
        region_risk_map = {
            'IN': 0.6,  # India
            'US': 0.4,
            'CN': 0.7,
            'RU': 0.75,
            'BR': 0.65
        }
        features_dict['geographic_risk_factor'] = df['region'].map(region_risk_map).fillna(0.5).values
        
        # Feature 17: device_exposure_hours (simulate: 1 to 87600 = 10 years)
        features_dict['device_exposure_hours'] = np.random.randint(24, 8760, size=len(df))
        
        # Feature 18: failed_auth_attempts (simulate: 0 to 10000)
        features_dict['failed_auth_attempts'] = np.random.randint(0, 10000, size=len(df))
        
        # Feature 19: config_hardening_score (0.0-10.0, simulate)
        features_dict['config_hardening_score'] = np.random.uniform(0.0, 10.0, size=len(df))
        
        # Feature 20: vendor_security_rating (1-5)
        vendor_ratings = {
            'Hikvision': 2,
            'Dahua': 2,
            'Axis': 4,
            'Bosch': 4,
            'Sony': 3,
            'unknown': 3
        }
        features_dict['vendor_security_rating'] = df['manufacturer'].map(vendor_ratings).fillna(3).values
        
        # Supporting Feature 21: manufacturer_encoded
        features_dict['manufacturer_encoded'] = self._encode_categorical(df['manufacturer'], 'manufacturer')
        
        # Supporting Feature 22: model_encoded
        features_dict['model_encoded'] = self._encode_categorical(df['model_number'], 'model')
        
        # Supporting Feature 23: os_type_encoded
        features_dict['os_type_encoded'] = self._encode_categorical(df['os_type'], 'os_type')
        
        # Supporting Feature 24: protocol_type_encoded
        features_dict['protocol_type_encoded'] = self._encode_categorical(df['protocol_type'], 'protocol')
        
        # Supporting Feature 25: region_encoded
        features_dict['region_encoded'] = self._encode_categorical(df['region'], 'region')
        
        # Supporting Feature 26: device_type_encoded
        features_dict['device_type_encoded'] = self._encode_categorical(df['device_type'], 'device_type')
        
        # Supporting Feature 27: scan_source_encoded
        features_dict['scan_source_encoded'] = self._encode_categorical(df['scan_source'], 'scan_source')
        
        # Supporting Feature 28: external_ip_detected_encoded
        features_dict['external_ip_detected_encoded'] = df['external_ip_detected'].map(
            {'': 0, 'FALSE': 0, 'TRUE': 1}
        ).fillna(0).values
        
        # Supporting Feature 29: patch_status_encoded
        features_dict['patch_status_encoded'] = self._encode_categorical(df['patch_status'], 'patch_status')
        
        # Combine into feature matrix
        feature_matrix = np.column_stack([features_dict[name] for name in self.feature_names])
        
        # Metadata
        metadata = {
            'feature_names': self.feature_names,
            'label_encoders': {k: list(v.classes_) for k, v in self.label_encoders.items()},
            'feature_count': len(self.feature_names),
            'sample_count': len(df)
        }
        
        return feature_matrix, metadata
    
    def _encode_categorical(self, series: pd.Series, name: str) -> np.ndarray:
        """Label encode categorical feature"""
        if name not in self.label_encoders:
            self.label_encoders[name] = LabelEncoder()
        
        # Handle unknown values
        filled = series.fillna('unknown')
        
        try:
            encoded = self.label_encoders[name].fit_transform(filled)
        except:
            # If fit_transform fails, create new encoder
            self.label_encoders[name] = LabelEncoder()
            encoded = self.label_encoders[name].fit_transform(filled)
        
        return encoded
    
    def normalize_features(self, X: np.ndarray) -> np.ndarray:
        """
        Normalize features using StandardScaler
        Binary and categorical features are excluded from scaling
        """
        # Indices of features to normalize (continuous features)
        normalize_indices = [0, 1, 2, 3, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]
        
        # Binary features (already 0/1)
        binary_indices = [4, 5, 6, 7, 27]
        
        # Categorical (label encoded, no normalization)
        categorical_indices = [20, 21, 22, 23, 24, 25, 26, 28]
        
        X_normalized = X.copy()
        
        # Normalize continuous features
        if hasattr(self.scaler, 'mean_'):
            # Transform using fitted scaler
            X_normalized[:, normalize_indices] = self.scaler.transform(X[:, normalize_indices])
        else:
            # Fit and transform
            X_normalized[:, normalize_indices] = self.scaler.fit_transform(X[:, normalize_indices])
        
        return X_normalized
    
    def create_target_variables(self, df: pd.DataFrame) -> Dict[str, np.ndarray]:
        """
        Create target variables for the 4 ML models
        
        Args:
            df: DataFrame with risk_level and CVE data
        
        Returns:
            Dict with y1, y2, y3, y4 targets
        """
        targets = {}
        
        # Target 1: breach_probability (regression 0-1)
        # Map risk_level to probability
        risk_to_prob = {
            '': 0.1,
            'LOW': 0.25,
            'MEDIUM': 0.5,
            'HIGH': 0.75,
            'CRITICAL': 0.9
        }
        targets['breach_probability'] = df['risk_level'].map(risk_to_prob).fillna(0.1).values
        
        # Target 2: attack_type_prediction (multiclass classification)
        # Simulate attack types based on features
        attack_types = []
        for _, row in df.iterrows():
            if row.get('default_password_status') == 'TRUE' or row.get('weak_password_detected'):
                attack_types.append('credential_attack')
            elif row.get('known_cve_count', 0) > 5:
                attack_types.append('firmware_exploit')
            elif row.get('insecure_services_count', 0) > 2:
                attack_types.append('injection')
            elif row.get('external_access'):
                attack_types.append('denial_of_service')
            else:
                attack_types.append('credential_attack')
        targets['attack_type'] = np.array(attack_types)
        
        # Target 3: compromise_impact_score (regression 0-100)
        # Calculate based on multiple factors
        impact_scores = []
        for _, row in df.iterrows():
            score = 0
            score += min(row.get('known_cve_count', 0) * 5, 25)  # CVE count impact
            score += min(row.get('open_ports_count', 0) * 3, 25)  # Exposure impact
            if row.get('external_access'):
                score += 25  # Internet exposure
            if row.get('encryption_enabled') == 'FALSE':
                score += 25  # No encryption
            impact_scores.append(min(score, 100))
        targets['impact_score'] = np.array(impact_scores)
        
        # Target 4: future_vulnerability_forecast (integer count)
        # Simulate based on current CVE count and vendor
        forecast = []
        for _, row in df.iterrows():
            current_cves = row.get('known_cve_count', 0)
            # High CVE count devices likely to get more
            expected_new = int(current_cves * 0.2) + np.random.randint(0, 5)
            forecast.append(expected_new)
        targets['future_vulns'] = np.array(forecast)
        
        return targets
    
    def extract_single_device_features(self, device_data: Dict) -> np.ndarray:
        """
        Extract features for a single device (for inference)
        
        Args:
            device_data: Dict with device information
        
        Returns:
            Feature vector of shape (1, 29)
        """
        features = []
        
        # Extract each feature
        features.append(device_data.get('open_ports_count', 0))
        features.append(device_data.get('known_cve_count', 0))
        features.append(device_data.get('cvss_max_score', 0.0))
        features.append(device_data.get('exploit_available_count', 0))
        features.append(1 if device_data.get('default_password_status') else 0)
        features.append(1 if device_data.get('weak_password_detected') else 0)
        features.append(1 if device_data.get('encryption_enabled') else 0)
        features.append(1 if device_data.get('external_access') else 0)
        features.append(device_data.get('firmware_age_days', 365))
        features.append(device_data.get('patch_delay_days', 180))
        features.append(device_data.get('insecure_services_count', 0))
        features.append(device_data.get('traffic_volume_mbps', 1.0))
        features.append(device_data.get('connection_count', 10))
        features.append(device_data.get('anomaly_score', 0.0))
        features.append(device_data.get('protocol_risk_score', 3.0))
        features.append(device_data.get('geographic_risk_factor', 0.5))
        features.append(device_data.get('device_exposure_hours', 720))
        features.append(device_data.get('failed_auth_attempts', 0))
        features.append(device_data.get('config_hardening_score', 5.0))
        features.append(device_data.get('vendor_security_rating', 3))
        
        # Categorical features (use label encoders)
        for cat_name in ['manufacturer', 'model', 'os_type', 'protocol', 'region', 
                         'device_type', 'scan_source']:
            value = device_data.get(cat_name, 'unknown')
            if cat_name in self.label_encoders:
                try:
                    encoded = self.label_encoders[cat_name].transform([value])[0]
                except:
                    encoded = 0
            else:
                encoded = 0
            features.append(encoded)
        
        # Last two binary features
        features.append(1 if device_data.get('external_ip_detected') else 0)
        features.append(device_data.get('patch_status_encoded', 0))
        
        return np.array(features).reshape(1, -1)


def load_and_prepare_dataset(csv_path: str) -> Tuple[np.ndarray, Dict, Dict]:
    """
    Load dataset and prepare features + targets
    
    Args:
        csv_path: Path to dataset.csv
    
    Returns:
        X: Feature matrix (n_samples, 29)
        y: Dict of target variables
        metadata: Feature engineering metadata
    """
    df = pd.read_csv(csv_path)
    
    engineer = FeatureEngineer()
    
    # Extract features
    X, metadata = engineer.extract_features_from_dataset(df)
    
    # Normalize
    X_normalized = engineer.normalize_features(X)
    
    # Create targets
    y = engineer.create_target_variables(df)
    
    # Add metadata
    metadata['dataset_path'] = csv_path
    metadata['dataset_size'] = len(df)
    
    return X_normalized, y, metadata


if __name__ == "__main__":
    # Test feature engineering
    import os
    
    dataset_path = os.path.join('..', 'dataset.csv')
    if os.path.exists(dataset_path):
        X, y, metadata = load_and_prepare_dataset(dataset_path)
        
        print("=" * 60)
        print("FEATURE ENGINEERING RESULTS")
        print("=" * 60)
        print(f"Feature matrix shape: {X.shape}")
        print(f"Number of features: {metadata['feature_count']}")
        print(f"Number of samples: {metadata['sample_count']}")
        print("\nTarget variables:")
        for key, val in y.items():
            print(f"  {key}: shape={val.shape}, dtype={val.dtype}")
        
        print("\nFeature names:")
        for i, name in enumerate(metadata['feature_names']):
            print(f"  {i:2d}. {name}")
        
        print("\nLabel encodings:")
        for encoder_name, classes in metadata['label_encoders'].items():
            print(f"  {encoder_name}: {len(classes)} classes")
        
        print("\nSample feature vector (first device):")
        print(X[0])
        
        print("\n" + "=" * 60)
        print("Feature engineering complete!")
        print("=" * 60)
    else:
        print(f"Dataset not found at {dataset_path}")
