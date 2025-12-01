"""
Enhanced ML Engine for VAPT Framework
Handles inference with all 4 ML models + risk scoring
"""

import os
import numpy as np
from typing import Dict, List
from joblib import load
import json


class VAPTMLEngine:
    """
    Comprehensive ML inference engine for VAPT predictions
    """
    
    def __init__(self, models_dir='ml/models', model_version='v2_0'):
        self.models_dir = models_dir
        self.model_version = model_version
        self.models = {}
        self.feature_engineer = None
        self.metadata = None
        
        self._load_models()
    
    def _load_models(self):
        """Load all trained models from disk"""
        print(f"Loading models from: {self.models_dir}")
        
        # Load metadata
        metadata_path = os.path.join(self.models_dir, f"model_metadata_{self.model_version}.json")
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)
            print(f"  ✓ Loaded metadata: {metadata_path}")
        else:
            print(f"  ⚠ Metadata not found: {metadata_path}")
        
        # Load feature engineer
        fe_path = os.path.join(self.models_dir, f"feature_engineer_{self.model_version}.pkl")
        if os.path.exists(fe_path):
            self.feature_engineer = load(fe_path)
            print(f"  ✓ Loaded feature engineer")
        else:
            print(f"  ⚠ Feature engineer not found, using default")
            from ml.feature_engineering import FeatureEngineer
            self.feature_engineer = FeatureEngineer()
        
        # Load all 4 models
        model_names = ['breach_probability', 'attack_type', 'impact_score', 'future_vulns']
        
        for model_name in model_names:
            model_path = os.path.join(self.models_dir, f"{model_name}_{self.model_version}.pkl")
            if os.path.exists(model_path):
                self.models[model_name] = load(model_path)
                print(f"  ✓ Loaded {model_name} model")
            else:
                print(f"  ⚠ Model not found: {model_path}")
        
        print(f"Loaded {len(self.models)}/4 models successfully")
        print()
    
    def predict_single_device(self, device_data: Dict) -> Dict:
        """
        Run all ML predictions for a single device
        
        Args:
            device_data: Dict with device features
        
        Returns:
            Dict with all predictions and risk scores
        """
        import pandas as pd
        
        # Extract features
        X = self.feature_engineer.extract_single_device_features(device_data)
        
        # Normalize
        X_norm = self.feature_engineer.normalize_features(X)
        
        # Convert to DataFrame with feature names to avoid sklearn warnings
        feature_names = self.feature_engineer.feature_names
        X_df = pd.DataFrame(X_norm, columns=feature_names)
        
        # Run all 4 models
        predictions = {}
        
        # Model 1: Breach Probability
        if 'breach_probability' in self.models:
            breach_prob = float(self.models['breach_probability'].predict(X_df)[0])
            breach_prob = np.clip(breach_prob, 0.0, 1.0)
            predictions['breach_probability'] = breach_prob
        else:
            predictions['breach_probability'] = 0.5
        
        # Model 2: Attack Type
        if 'attack_type' in self.models:
            attack_type = self.models['attack_type'].predict(X_df)[0]
            attack_proba = self.models['attack_type'].predict_proba(X_df)[0]
            predictions['attack_type_prediction'] = str(attack_type)
            predictions['attack_type_confidence'] = float(attack_proba.max())
        else:
            predictions['attack_type_prediction'] = 'credential_attack'
            predictions['attack_type_confidence'] = 0.5
        
        # Model 3: Impact Score
        if 'impact_score' in self.models:
            impact = float(self.models['impact_score'].predict(X_df)[0])
            impact = np.clip(impact, 0.0, 100.0)
            predictions['compromise_impact_score'] = impact
        else:
            predictions['compromise_impact_score'] = 50.0
        
        # Model 4: Future Vulnerabilities
        if 'future_vulns' in self.models:
            future_vulns = int(max(0, round(self.models['future_vulns'].predict(X_df)[0])))
            predictions['future_vulnerability_forecast'] = future_vulns
        else:
            predictions['future_vulnerability_forecast'] = 0
        
        # Post-processing: Calculate derived metrics
        predictions.update(self._calculate_risk_metrics(predictions, device_data))
        
        return predictions
    
    def predict_batch(self, devices_data: List[Dict]) -> List[Dict]:
        """
        Run predictions for multiple devices
        
        Args:
            devices_data: List of device feature dicts
        
        Returns:
            List of prediction dicts
        """
        results = []
        
        for device_data in devices_data:
            try:
                prediction = self.predict_single_device(device_data)
                prediction['device_ip'] = device_data.get('ip_address', 'unknown')
                results.append(prediction)
            except Exception as e:
                print(f"Error predicting for device {device_data.get('ip_address')}: {e}")
                results.append({
                    'device_ip': device_data.get('ip_address', 'unknown'),
                    'error': str(e)
                })
        
        return results
    
    def _calculate_risk_metrics(self, predictions: Dict, device_data: Dict) -> Dict:
        """
        Calculate derived risk metrics and statuses
        
        Args:
            predictions: Dict with ML model predictions
            device_data: Original device data
        
        Returns:
            Dict with calculated metrics
        """
        metrics = {}
        
        breach_prob = predictions['breach_probability']
        impact_score = predictions['compromise_impact_score']
        cve_count = device_data.get('known_cve_count', 0)
        cvss_max = device_data.get('cvss_max_score', 0.0)
        exploit_count = device_data.get('exploit_available_count', 0)
        encrypted = device_data.get('encryption_enabled', False)
        
        # 1. Vulnerability Status (based on breach probability)
        if breach_prob >= 0.7:
            metrics['vulnerability_status'] = 'CRITICAL'
        elif breach_prob >= 0.5:
            metrics['vulnerability_status'] = 'HIGH'
        elif breach_prob >= 0.3:
            metrics['vulnerability_status'] = 'MEDIUM'
        else:
            metrics['vulnerability_status'] = 'LOW'
        
        # 2. Predicted Risk Level (aggregated score)
        risk_score = (
            breach_prob * 0.35 +
            (impact_score / 100) * 0.30 +
            min(cve_count / 10, 1.0) * 0.15 +
            (cvss_max / 10) * 0.20
        )
        
        if risk_score >= 0.8:
            metrics['predicted_risk_level'] = 'CRITICAL'
        elif risk_score >= 0.6:
            metrics['predicted_risk_level'] = 'HIGH'
        elif risk_score >= 0.4:
            metrics['predicted_risk_level'] = 'MEDIUM'
        else:
            metrics['predicted_risk_level'] = 'LOW'
        
        metrics['risk_score'] = float(risk_score)
        
        # 3. Time to Exploit (hours)
        base_time = 720  # 30 days in hours
        
        exploit_factor = 1 - (exploit_count / max(cve_count, 1))
        encryption_factor = 0.5 if encrypted else 1.0
        
        tte = int(base_time * (1 - breach_prob) * exploit_factor * encryption_factor)
        metrics['time_to_exploit_hours'] = max(1, tte)
        
        # 4. Exploitability Score (0-100)
        exploitability = min(100, (
            cvss_max * 10 +
            (exploit_count * 5) +
            (20 if not encrypted else 0) +
            (15 if device_data.get('external_access') else 0) +
            (25 if device_data.get('default_password_status') else 0)
        ))
        metrics['exploitability_score'] = float(exploitability)
        
        # 5. Remediation Priority
        if risk_score >= 0.8:
            metrics['remediation_priority'] = 'P1_CRITICAL'
            metrics['remediation_sla_hours'] = 24
        elif risk_score >= 0.6:
            metrics['remediation_priority'] = 'P2_HIGH'
            metrics['remediation_sla_hours'] = 168  # 7 days
        elif risk_score >= 0.4:
            metrics['remediation_priority'] = 'P3_MEDIUM'
            metrics['remediation_sla_hours'] = 720  # 30 days
        else:
            metrics['remediation_priority'] = 'P4_LOW'
            metrics['remediation_sla_hours'] = 2160  # 90 days
        
        return metrics
    
    def generate_recommendations(self, device_data: Dict, predictions: Dict) -> List[Dict]:
        """
        Generate prioritized remediation recommendations
        
        Args:
            device_data: Device information
            predictions: ML predictions
        
        Returns:
            List of recommendation dicts
        """
        recommendations = []
        
        # Recommendation 1: Default credentials
        if device_data.get('default_password_status'):
            recommendations.append({
                'priority': 'P1_CRITICAL',
                'action': 'Change Default Credentials',
                'description': 'Device is using default credentials (admin:admin or similar)',
                'steps': [
                    f"1. Access device web interface at https://{device_data.get('ip_address')}",
                    "2. Login with current credentials",
                    "3. Navigate to System > User Management",
                    "4. Change admin password to strong password (12+ characters, mixed case, numbers, symbols)",
                    "5. Save and verify new credentials work",
                    "6. Disable or remove any unused user accounts"
                ],
                'estimated_effort': '15 minutes',
                'business_impact': 'Eliminates #1 attack vector for CCTV/DVR devices',
                'cvss_reduction': 7.5
            })
        
        # Recommendation 2: Firmware update
        if device_data.get('patch_delay_days', 0) > 180:
            recommendations.append({
                'priority': 'P2_HIGH',
                'action': 'Update Firmware',
                'description': f"Firmware is {device_data.get('firmware_age_days', 0)} days old",
                'steps': [
                    f"1. Download latest firmware from {device_data.get('manufacturer', 'manufacturer')} website",
                    "2. Backup current device configuration",
                    "3. Access System > Maintenance > Firmware Upgrade",
                    "4. Upload firmware file",
                    "5. Wait for update to complete (10-15 minutes)",
                    "6. Verify device functionality",
                    "7. Restore configuration if needed"
                ],
                'estimated_effort': '1 hour',
                'business_impact': f"Patches {device_data.get('known_cve_count', 0)} known CVEs",
                'cvss_reduction': min(device_data.get('cvss_max_score', 0), 9.0)
            })
        
        # Recommendation 3: Enable encryption
        if not device_data.get('encryption_enabled'):
            recommendations.append({
                'priority': 'P2_HIGH',
                'action': 'Enable HTTPS/TLS Encryption',
                'description': 'Device uses unencrypted HTTP/RTSP protocols',
                'steps': [
                    "1. Access System > Network > Advanced Settings",
                    "2. Enable HTTPS (port 443)",
                    "3. Generate or upload SSL certificate",
                    "4. Disable HTTP (port 80) after testing HTTPS",
                    "5. Enable RTSP over TLS (RTSPS) if available",
                    "6. Test encrypted connections"
                ],
                'estimated_effort': '30 minutes',
                'business_impact': 'Prevents man-in-the-middle attacks and credential sniffing',
                'cvss_reduction': 4.5
            })
        
        # Recommendation 4: Network segmentation
        if device_data.get('external_access'):
            recommendations.append({
                'priority': 'P1_CRITICAL',
                'action': 'Implement Network Segmentation',
                'description': 'Device is accessible from the internet',
                'steps': [
                    "1. Move device to isolated VLAN",
                    "2. Configure firewall to block direct internet access",
                    "3. Allow access only from management network",
                    "4. Set up VPN for remote access",
                    "5. Implement IP whitelist for allowed source IPs",
                    "6. Test connectivity from authorized networks only"
                ],
                'estimated_effort': '2 hours',
                'business_impact': 'Eliminates external attack surface, reduces risk by 80%',
                'cvss_reduction': 9.0
            })
        
        # Recommendation 5: Attack-specific mitigation
        attack_type = predictions.get('attack_type_prediction')
        if attack_type == 'credential_attack':
            recommendations.append({
                'priority': 'P1_CRITICAL',
                'action': 'Implement Account Lockout Policy',
                'description': f"ML model predicts {attack_type} with {predictions.get('attack_type_confidence', 0)*100:.0f}% confidence",
                'steps': [
                    "1. Access System > Security > Authentication",
                    "2. Enable account lockout after 5 failed login attempts",
                    "3. Set lockout duration to 30 minutes",
                    "4. Enable login notification emails",
                    "5. Review authentication logs regularly",
                    "6. Consider implementing two-factor authentication if available"
                ],
                'estimated_effort': '20 minutes',
                'business_impact': 'Mitigates brute-force credential attacks',
                'cvss_reduction': 5.0
            })
        
        # Sort by priority
        priority_order = {'P1_CRITICAL': 0, 'P2_HIGH': 1, 'P3_MEDIUM': 2, 'P4_LOW': 3}
        recommendations.sort(key=lambda x: priority_order.get(x['priority'], 4))
        
        return recommendations
    
    def get_model_info(self) -> Dict:
        """Return information about loaded models"""
        return {
            'models_loaded': list(self.models.keys()),
            'model_version': self.model_version,
            'models_dir': self.models_dir,
            'metadata': self.metadata
        }


# Singleton instance
_engine = None

def get_engine(models_dir='ml/models', model_version='v2_0'):
    """Get singleton ML engine instance"""
    global _engine
    if _engine is None:
        _engine = VAPTMLEngine(models_dir, model_version)
    return _engine


# Example usage
if __name__ == "__main__":
    # Test the ML engine
    engine = get_engine()
    
    # Sample device data
    test_device = {
        'ip_address': '103.186.230.38',
        'manufacturer': 'Hikvision',
        'model': 'DS-2CD2142FWD-I',
        'firmware_version': 'V5.6.3',
        'open_ports_count': 4,
        'known_cve_count': 23,
        'cvss_max_score': 9.8,
        'exploit_available_count': 7,
        'default_password_status': True,
        'weak_password_detected': True,
        'encryption_enabled': False,
        'external_access': True,
        'firmware_age_days': 2190,
        'patch_delay_days': 500,
        'insecure_services_count': 2,
        'region': 'IN',
        'protocol': 'RTSP',
        'device_type': 'CCTV'
    }
    
    print("=" * 70)
    print("ML ENGINE TEST")
    print("=" * 70)
    print()
    
    print(f"Testing device: {test_device['ip_address']}")
    print()
    
    # Run prediction
    predictions = engine.predict_single_device(test_device)
    
    print("ML Predictions:")
    print("-" * 70)
    for key, value in predictions.items():
        if isinstance(value, float):
            print(f"  {key:30s}: {value:.4f}")
        else:
            print(f"  {key:30s}: {value}")
    
    print()
    print("Remediation Recommendations:")
    print("-" * 70)
    
    recommendations = engine.generate_recommendations(test_device, predictions)
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. [{rec['priority']}] {rec['action']}")
        print(f"   Effort: {rec['estimated_effort']}")
        print(f"   Impact: {rec['business_impact']}")
        print(f"   CVSS Reduction: {rec['cvss_reduction']}")
    
    print()
    print("=" * 70)
