"""
RAG Document Builder for SankalpAI Assistant
Converts MongoDB device scan results into RAG documents for Chroma DB indexing.
"""

from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class RAGDocumentBuilder:
    """Builds RAG documents from device scan data."""
    
    @staticmethod
    def device_to_rag_doc(device: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convert a device document from MongoDB to RAG format.
        
        Args:
            device: Device document from MongoDB
            
        Returns:
            RAG document with id, metadata, content, and raw data
        """
        # Extract key fields
        device_id = device.get('_id') or device.get('device_id') or f"device-{device.get('ip_address', 'unknown')}"
        ip_address = device.get('ip_address', 'Unknown')
        port = device.get('port', 'Unknown')
        vendor = device.get('vendor', 'Unknown')
        model = device.get('model', 'Unknown')
        version = device.get('version', 'Unknown')
        product = device.get('product', 'Unknown')
        
        # Vulnerability information
        vuln_count = device.get('vuln_count', 0)
        cve_list = device.get('cve_list', [])
        risk_score = device.get('risk_score', 0)
        
        # Network information
        ports = device.get('ports', [])
        if isinstance(ports, list):
            ports_str = ', '.join(map(str, ports))
        else:
            ports_str = str(ports)
        
        # Security flags
        weak_password = device.get('weak_password_detected', False)
        external_access = device.get('external_ip_detected', False)
        default_creds = device.get('default_credentials', False)
        
        # Location
        city = device.get('city', 'Unknown')
        country = device.get('country', 'Unknown')
        
        # Build content summary
        content_parts = [
            f"Device ID: {device_id}",
            f"IP Address: {ip_address}",
            f"Port: {port}",
            f"Vendor: {vendor}",
            f"Model: {model}",
            f"Product: {product}",
            f"Firmware Version: {version}",
            f"Open Ports: {ports_str}",
            f"Vulnerability Count: {vuln_count}",
            f"Risk Score: {risk_score}",
            f"Location: {city}, {country}",
        ]
        
        # Add security concerns
        security_issues = []
        if weak_password:
            security_issues.append("Weak password detected")
        if external_access:
            security_issues.append("External IP access detected")
        if default_creds:
            security_issues.append("Default credentials found")
        
        if security_issues:
            content_parts.append(f"Security Issues: {', '.join(security_issues)}")
        
        if cve_list:
            cve_str = ', '.join(cve_list[:5])  # First 5 CVEs
            if len(cve_list) > 5:
                cve_str += f" and {len(cve_list) - 5} more"
            content_parts.append(f"Known CVEs: {cve_str}")
        
        content = " | ".join(content_parts)
        
        # Build metadata
        metadata = {
            "doc_type": "device_report",
            "device_id": str(device_id),
            "ip_address": str(ip_address),
            "port": str(port),
            "vendor": str(vendor),
            "model": str(model),
            "vuln_count": int(vuln_count),
            "risk_score": float(risk_score) if risk_score else 0.0,
            "city": str(city),
            "country": str(country),
            "scan_ts": device.get('last_scan_time', datetime.utcnow().isoformat()),
            "source": device.get('scan_source', 'mongodb')
        }
        
        return {
            "id": str(device_id),
            "metadata": metadata,
            "content": content,
            "raw": device
        }
    
    @staticmethod
    def build_from_devices(devices: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Build RAG documents from a list of device documents.
        
        Args:
            devices: List of device documents from MongoDB
            
        Returns:
            List of RAG documents
        """
        rag_docs = []
        for device in devices:
            try:
                rag_doc = RAGDocumentBuilder.device_to_rag_doc(device)
                rag_docs.append(rag_doc)
            except Exception as e:
                logger.error(f"Error converting device to RAG doc: {e}")
                continue
        
        logger.info(f"Built {len(rag_docs)} RAG documents from {len(devices)} devices")
        return rag_docs
    
    @staticmethod
    def build_vulnerability_summary(devices: List[Dict[str, Any]]) -> str:
        """
        Build a summary document about overall vulnerability landscape.
        
        Args:
            devices: List of device documents
            
        Returns:
            Summary text for RAG indexing
        """
        if not devices:
            return "No devices scanned yet."
        
        total_devices = len(devices)
        vulnerable_devices = sum(1 for d in devices if d.get('vuln_count', 0) > 0)
        total_vulns = sum(d.get('vuln_count', 0) for d in devices)
        
        # Risk distribution
        critical = sum(1 for d in devices if d.get('vuln_count', 0) >= 20)
        high = sum(1 for d in devices if 10 <= d.get('vuln_count', 0) < 20)
        medium = sum(1 for d in devices if 5 <= d.get('vuln_count', 0) < 10)
        low = sum(1 for d in devices if 0 < d.get('vuln_count', 0) < 5)
        
        # Common vendors
        vendors = {}
        for d in devices:
            vendor = d.get('vendor', 'Unknown')
            vendors[vendor] = vendors.get(vendor, 0) + 1
        
        top_vendors = sorted(vendors.items(), key=lambda x: x[1], reverse=True)[:5]
        
        summary = f"""
Network Security Summary:
- Total Devices Scanned: {total_devices}
- Vulnerable Devices: {vulnerable_devices} ({vulnerable_devices/total_devices*100:.1f}%)
- Total Vulnerabilities: {total_vulns}

Risk Distribution:
- Critical Risk (20+ vulns): {critical} devices
- High Risk (10-19 vulns): {high} devices
- Medium Risk (5-9 vulns): {medium} devices
- Low Risk (1-4 vulns): {low} devices
- Secure (0 vulns): {total_devices - vulnerable_devices} devices

Top Vendors:
{chr(10).join([f"- {vendor}: {count} devices" for vendor, count in top_vendors])}

This data represents the current state of CCTV/DVR devices in the network.
        """.strip()
        
        return summary
