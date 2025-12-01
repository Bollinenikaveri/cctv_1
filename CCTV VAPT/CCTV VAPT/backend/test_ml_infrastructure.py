"""Test script to verify ML infrastructure."""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))


async def test_ml_orchestrator():
    """Test ML orchestrator loading."""
    print("=" * 60)
    print("Testing ML Orchestrator")
    print("=" * 60)
    
    try:
        from ml.ml_orchestrator import MLOrchestrator
        
        orchestrator = MLOrchestrator()
        await orchestrator.load_models()
        
        # Test feature building
        test_device = {
            "ip_address": "192.168.1.100",
            "product": "Hikvision DS-2CD2143",
            "version": "V5.5.82",
            "os": "Embedded Linux",
            "country": "India",
            "isp": "Reliance Jio",
            "scan_results": {
                "open_ports_count": 3,
                "firmware_age_days": 800,
                "default_password": True,
                "encryption_enabled": False,
                "shodan_exposure": 0.7,
                "failed_login_count": 12,
                "traffic_anomaly_score": 0.45,
                "protocol": "rtsp",
                "tags": ["camera", "rtsp"]
            },
            "vulnerabilities": {
                "vuln_count": 5,
                "cve_list": ["CVE-2021-36260"],
                "cvss_max_score": 9.8,
                "cvss_avg_score": 8.3,
                "exploitability_score": 0.78
            }
        }
        
        features = orchestrator.build_features(test_device)
        print(f"✅ Features built: {len(features)} features")
        
        predictions = orchestrator.predict_all(features)
        print(f"✅ Predictions generated:")
        print(f"   - Breach Probability: {predictions['breach_probability']:.2%}")
        print(f"   - Attack Type: {predictions['attack_type']}")
        print(f"   - Severity: {predictions['severity']}")
        print(f"   - Future Vulnerability: {predictions['future_vulnerability_label']}")
        print(f"   - Risk Score: {predictions['risk_score']:.2f}")
        
        return True
    except Exception as e:
        print(f"❌ ML Orchestrator test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_mitigation_engine():
    """Test mitigation engine."""
    print("\n" + "=" * 60)
    print("Testing Mitigation Engine")
    print("=" * 60)
    
    try:
        from utils.mitigation_engine import MitigationEngine
        
        engine = MitigationEngine()
        
        test_scan = {
            "ip_address": "192.168.1.100",
            "port": 554,
            "product": "Hikvision DS-2CD2143",
            "vulnerabilities": "CVE-2021-36260",
            "firmware_age_days": 800,
            "default_password": True,
            "encryption_enabled": False,
            "shodan_exposure": 0.7,
            "failed_login_count": 12
        }
        
        recommendations = engine.generate_recommendations(
            scan_row=test_scan,
            breach_prob=0.86,
            attack_type="RTSP/ONVIF Exploitation",
            severity="High",
            future_vul="High"
        )
        
        print(f"✅ Generated {recommendations['total_recommendations']} recommendations")
        print(f"   - Critical: {recommendations['critical_count']}")
        print(f"   - High: {recommendations['high_count']}")
        print(f"   - Exposure Score: {recommendations['exposure_score']:.2f}")
        
        return True
    except Exception as e:
        print(f"❌ Mitigation Engine test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_cve_matcher():
    """Test CVE matcher."""
    print("\n" + "=" * 60)
    print("Testing CVE Matcher")
    print("=" * 60)
    
    try:
        from utils.cve_matcher import map_product_to_cves
        
        cve_data = await map_product_to_cves("Hikvision DS-2CD2143", "V5.5.82")
        
        print(f"✅ CVE mapping successful:")
        print(f"   - Vulnerabilities: {cve_data['vuln_count']}")
        print(f"   - CVEs: {', '.join(cve_data['cve_list'])}")
        print(f"   - Max CVSS: {cve_data['cvss_max_score']}")
        
        return True
    except Exception as e:
        print(f"❌ CVE Matcher test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests."""
    print("\n🔧 CCTV VAPT Backend ML Infrastructure Tests\n")
    
    results = []
    
    # Test ML Orchestrator
    results.append(await test_ml_orchestrator())
    
    # Test Mitigation Engine
    results.append(await test_mitigation_engine())
    
    # Test CVE Matcher
    results.append(await test_cve_matcher())
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✅ All tests passed!")
        return 0
    else:
        print("❌ Some tests failed")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
