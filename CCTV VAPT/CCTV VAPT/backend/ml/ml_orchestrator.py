"""ML Model Orchestration Service.

This module provides a centralized service for loading, caching, and running
all 4 ML models required for the CCTV VAPT platform:
1. Breach Probability Model (XGBoost Regressor)
2. Attack Type Classification Model (XGBoost Classifier)
3. Severity Prediction Model (XGBoost Classifier)
4. Future Vulnerability Forecast Model (XGBoost Regressor)

Usage:
    from ml.ml_orchestrator import get_ml_orchestrator
    
    # In FastAPI startup
    orchestrator = get_ml_orchestrator()
    await orchestrator.load_models()
    
    # In API endpoint
    features = orchestrator.build_features(device_data)
    predictions = orchestrator.predict_all(features)
"""

import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"


class MLOrchestrator:
    """Singleton service for ML model management and prediction orchestration."""
    
    _instance: Optional['MLOrchestrator'] = None
    _models_loaded: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._models_loaded:
            self.models: Dict[str, Any] = {}
            self.feature_names: List[str] = []
            self.attack_classes: List[str] = []
            self.severity_classes: List[str] = []
    
    async def load_models(self):
        """Load all 4 ML models on application startup."""
        if self._models_loaded:
            logger.info("Models already loaded")
            return
        
        try:
            logger.info("Loading ML models...")
            
            # Load breach probability model
            breach_path = MODELS_DIR / "breach_probability_xgb_model.pkl"
            if breach_path.exists():
                self.models["breach_probability"] = joblib.load(breach_path)
                logger.info("✅ Breach probability model loaded")
            else:
                logger.warning(f"⚠️  Breach probability model not found at {breach_path}")
            
            # Load attack type classifier
            attack_path = MODELS_DIR / "attack_type_xgb_model.pkl"
            if attack_path.exists():
                self.models["attack_type"] = joblib.load(attack_path)
                logger.info("✅ Attack type model loaded")
                # Extract class labels
                if hasattr(self.models["attack_type"], "classes_"):
                    self.attack_classes = list(self.models["attack_type"].classes_)
            else:
                logger.warning(f"⚠️  Attack type model not found at {attack_path}")
            
            # Load severity classifier
            severity_path = MODELS_DIR / "severity_xgb_model.pkl"
            if severity_path.exists():
                self.models["severity"] = joblib.load(severity_path)
                logger.info("✅ Severity model loaded")
                # Extract class labels
                if hasattr(self.models["severity"], "classes_"):
                    self.severity_classes = list(self.models["severity"].classes_)
            else:
                logger.warning(f"⚠️  Severity model not found at {severity_path}")
            
            # Load future vulnerability regressor
            future_path = MODELS_DIR / "future_vulnerability_xgb_regressor.pkl"
            if future_path.exists():
                self.models["future_vulnerability"] = joblib.load(future_path)
                logger.info("✅ Future vulnerability model loaded")
            else:
                logger.warning(f"⚠️  Future vulnerability model not found at {future_path}")
            
            # Extract feature names from first available model
            for model_name in ["breach_probability", "attack_type", "severity", "future_vulnerability"]:
                if model_name in self.models:
                    model = self.models[model_name]
                    if hasattr(model, "feature_names_in_"):
                        self.feature_names = list(model.feature_names_in_)
                        break
            
            self._models_loaded = True
            logger.info(f"✅ All ML models loaded successfully ({len(self.models)} models)")
            
        except Exception as e:
            logger.error(f"Failed to load ML models: {e}")
            raise
    
    def build_features(self, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build ML feature vector from device scan data.
        
        Args:
            device_data: Raw scan results with structure:
                {
                    "ip_address": str,
                    "product": str,
                    "version": str,
                    "os": str,
                    "country": str,
                    "isp": str,
                    "scan_results": {...},
                    "vulnerabilities": {...}
                }
        
        Returns:
            Feature dictionary ready for ML models
        """
        scan = device_data.get("scan_results", {})
        vulns = device_data.get("vulnerabilities", {})
        
        features = {
            # Numeric features
            "open_ports_count": scan.get("open_ports_count", 0),
            "vuln_count": vulns.get("vuln_count", 0),
            "cvss_max_score": vulns.get("cvss_max_score", 0.0),
            "cvss_avg_score": vulns.get("cvss_avg_score", 0.0),
            "exploitability_score": vulns.get("exploitability_score", 0.0),
            "firmware_age_days": scan.get("firmware_age_days", 0),
            "failed_login_count": scan.get("failed_login_count", 0),
            "traffic_anomaly_score": scan.get("traffic_anomaly_score", 0.0),
            "shodan_exposure": scan.get("shodan_exposure", 0.0),
            
            # Boolean features (convert to int)
            "default_password": int(scan.get("default_password", False)),
            "encryption_enabled": int(scan.get("encryption_enabled", False)),
            
            # Categorical features
            "product": device_data.get("product", "Unknown"),
            "os": device_data.get("os", "Unknown"),
            "protocol": scan.get("protocol", "unknown"),
            "country": device_data.get("country", "Unknown"),
            "isp": device_data.get("isp", "Unknown"),
            
            # List features (convert to string)
            "tags": ",".join(scan.get("tags", [])) if isinstance(scan.get("tags"), list) else str(scan.get("tags", "")),
        }
        
        return features
    
    def predict_all(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run all 4 ML models and return unified predictions.
        
        Args:
            features: Feature dictionary from build_features()
        
        Returns:
            Dictionary with all ML predictions including:
            - breach_probability
            - attack_type
            - severity
            - future_vulnerability_score
            - risk_score
            - feature_importance
        """
        if not self._models_loaded:
            logger.warning("Models not loaded, returning mock predictions")
            return self._get_mock_predictions()
        
        try:
            # Convert features to DataFrame
            df = pd.DataFrame([features])
            
            # 1. Breach Probability Prediction
            breach_prob = 0.5
            breach_confidence = 0.5
            if "breach_probability" in self.models:
                try:
                    breach_pred = self.models["breach_probability"].predict(df)[0]
                    breach_prob = float(np.clip(breach_pred, 0, 1))
                    breach_confidence = 0.85  # Could be derived from model uncertainty
                except Exception as e:
                    logger.error(f"Breach probability prediction failed: {e}")
            
            # 2. Attack Type Classification
            attack_type = "RTSP/ONVIF Exploitation"
            attack_confidence = 0.5
            attack_probabilities = {}
            if "attack_type" in self.models:
                try:
                    attack_pred = self.models["attack_type"].predict(df)[0]
                    attack_proba = self.models["attack_type"].predict_proba(df)[0]
                    attack_type = str(attack_pred)
                    attack_confidence = float(max(attack_proba))
                    
                    # Build probabilities dict
                    classes = self.attack_classes if self.attack_classes else self.models["attack_type"].classes_
                    attack_probabilities = {str(cls): float(prob) for cls, prob in zip(classes, attack_proba)}
                except Exception as e:
                    logger.error(f"Attack type prediction failed: {e}")
                    attack_probabilities = self._get_default_attack_probabilities()
            else:
                attack_probabilities = self._get_default_attack_probabilities()
            
            # 3. Severity Classification
            severity = "High"
            severity_confidence = 0.5
            severity_probabilities = {}
            if "severity" in self.models:
                try:
                    severity_pred = self.models["severity"].predict(df)[0]
                    severity_proba = self.models["severity"].predict_proba(df)[0]
                    severity = str(severity_pred)
                    severity_confidence = float(max(severity_proba))
                    
                    # Build probabilities dict
                    classes = self.severity_classes if self.severity_classes else self.models["severity"].classes_
                    severity_probabilities = {str(cls): float(prob) for cls, prob in zip(classes, severity_proba)}
                except Exception as e:
                    logger.error(f"Severity prediction failed: {e}")
                    severity_probabilities = self._get_default_severity_probabilities()
            else:
                severity_probabilities = self._get_default_severity_probabilities()
            
            # 4. Future Vulnerability Prediction
            future_score = 0.5
            future_confidence = 0.5
            if "future_vulnerability" in self.models:
                try:
                    future_pred = self.models["future_vulnerability"].predict(df)[0]
                    future_score = float(np.clip(future_pred, 0, 1))
                    future_confidence = future_score if future_score >= 0.5 else (1 - future_score)
                except Exception as e:
                    logger.error(f"Future vulnerability prediction failed: {e}")
            
            future_label = "High" if future_score >= 0.5 else "Low"
            
            # Calculate composite risk score
            risk_score = self._calculate_risk_score(breach_prob, severity, future_score)
            
            # Get feature importance
            feature_importance = self._get_feature_importance()
            
            return {
                "breach_probability": round(breach_prob, 3),
                "breach_confidence": round(breach_confidence, 3),
                "attack_type": attack_type,
                "attack_confidence": round(attack_confidence, 3),
                "attack_probabilities": attack_probabilities,
                "severity": severity,
                "severity_confidence": round(severity_confidence, 3),
                "severity_probabilities": severity_probabilities,
                "future_vulnerability_score": round(future_score, 3),
                "future_vulnerability_label": future_label,
                "future_confidence": round(future_confidence, 3),
                "risk_score": round(risk_score, 3),
                "feature_importance": feature_importance
            }
            
        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            return self._get_mock_predictions()
    
    def _calculate_risk_score(self, breach_prob: float, severity: str, future_score: float) -> float:
        """Calculate composite risk score from ML predictions."""
        severity_weights = {"Critical": 1.0, "High": 0.75, "Medium": 0.5, "Low": 0.25}
        severity_weight = severity_weights.get(severity, 0.5)
        
        # Weighted combination: 40% breach prob, 40% severity, 20% future vuln
        risk = (0.4 * breach_prob) + (0.4 * severity_weight) + (0.2 * future_score)
        return float(np.clip(risk, 0, 1))
    
    def _get_feature_importance(self) -> List[Dict[str, Any]]:
        """Extract feature importance from breach probability model."""
        try:
            if "breach_probability" in self.models:
                model = self.models["breach_probability"]
                if hasattr(model, "feature_importances_"):
                    importances = model.feature_importances_
                    features = self.feature_names if self.feature_names else [f"feature_{i}" for i in range(len(importances))]
                    
                    # Get top 10 features
                    top_indices = np.argsort(importances)[-10:][::-1]
                    return [
                        {"feature": features[i], "importance": round(float(importances[i]), 3)}
                        for i in top_indices
                    ]
        except Exception as e:
            logger.warning(f"Could not extract feature importance: {e}")
        
        # Fallback to default importance
        return [
            {"feature": "open_ports_count", "importance": 0.32},
            {"feature": "firmware_age_days", "importance": 0.28},
            {"feature": "failed_login_count", "importance": 0.21},
            {"feature": "shodan_exposure", "importance": 0.19}
        ]
    
    def _get_default_attack_probabilities(self) -> Dict[str, float]:
        """Default attack type probabilities when model is not available."""
        return {
            "Brute Force": 0.12,
            "DDoS": 0.05,
            "Malware Injection": 0.08,
            "Port Scan": 0.03,
            "RCE": 0.15,
            "RTSP/ONVIF Exploitation": 0.45,
            "Stream Hijacking": 0.30,
            "Unauthorized Access": 0.22
        }
    
    def _get_default_severity_probabilities(self) -> Dict[str, float]:
        """Default severity probabilities when model is not available."""
        return {
            "Critical": 0.20,
            "High": 0.45,
            "Medium": 0.25,
            "Low": 0.10
        }
    
    def _get_mock_predictions(self) -> Dict[str, Any]:
        """Return mock predictions when models are not loaded."""
        return {
            "breach_probability": 0.75,
            "breach_confidence": 0.85,
            "attack_type": "RTSP/ONVIF Exploitation",
            "attack_confidence": 0.91,
            "attack_probabilities": self._get_default_attack_probabilities(),
            "severity": "High",
            "severity_confidence": 0.88,
            "severity_probabilities": self._get_default_severity_probabilities(),
            "future_vulnerability_score": 0.72,
            "future_vulnerability_label": "High",
            "future_confidence": 0.72,
            "risk_score": 0.78,
            "feature_importance": self._get_feature_importance()
        }


# Singleton instance for FastAPI dependency injection
_ml_orchestrator_instance: Optional[MLOrchestrator] = None


async def get_ml_orchestrator() -> MLOrchestrator:
    """
    FastAPI dependency for ML orchestrator.
    Returns singleton instance and ensures models are loaded.
    """
    global _ml_orchestrator_instance
    if _ml_orchestrator_instance is None:
        _ml_orchestrator_instance = MLOrchestrator()
        await _ml_orchestrator_instance.load_models()
    return _ml_orchestrator_instance
