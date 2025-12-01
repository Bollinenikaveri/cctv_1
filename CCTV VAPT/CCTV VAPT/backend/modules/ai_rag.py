import os
import logging
import httpx
from typing import List, Dict, Any, Optional
from core.config import get_settings

logger = logging.getLogger(__name__)

class AIAssistant:
    """
    AI Assistant using Hugging Face API for chat responses.
    Falls back to demo mode if API key is not configured.
    """
    def __init__(self):
        self.settings = get_settings()
        self.use_demo_mode = not self.settings.hf_api_key
        
        if self.use_demo_mode:
            logger.warning("AI Assistant running in DEMO MODE (no HF_API_KEY configured)")
        else:
            logger.info("AI Assistant initialized with Hugging Face API")

    def build_index_from_docs(self, docs_path: str = "docs/ai_knowledge"):
        """
        Placeholder for RAG index building.
        In demo mode, this does nothing.
        """
        logger.info("Index building not implemented in current mode.")
        return

    async def query_async(self, user_query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Async query method for AI assistant.
        """
        # Construct context string
        context_str = ""
        if context:
            context_str = f"""
CURRENT CCTV DEVICE CONTEXT:
- IP: {context.get('ip_address', 'Unknown')}
- Vendor: {context.get('vendor', 'Unknown')}
- Model: {context.get('model', 'Unknown')}
- Firmware: {context.get('version', 'Unknown')}
- Open Ports: {context.get('ports', [])}
- Vulnerabilities Count: {context.get('vuln_count', 0)}
- Risk Score: {context.get('risk_score', 'Unknown')}
"""

        # Build the full prompt
        full_prompt = f"""You are an expert AI Security Assistant for a CCTV VAPT Platform.
Your goal is to help security professionals identify and mitigate risks in surveillance networks.

GUIDELINES:
1. Explain vulnerabilities clearly (Impact, Ease of Exploit).
2. Provide step-by-step mitigation (Patching, Configuration, Segmentation).
3. DO NOT provide exploit code or instructions for illegal hacking.
4. Focus on defensive security and hardening.

{context_str}

USER QUESTION: {user_query}

ANSWER (be concise and actionable):"""

        # Demo mode fallback
        if self.use_demo_mode:
            return self._generate_demo_response(user_query, context)

        # Use Hugging Face API
        try:
            url = f"{self.settings.hf_api_url}/{self.settings.hf_model}"
            headers = {
                "Authorization": f"Bearer {self.settings.hf_api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "inputs": full_prompt,
                "parameters": {
                    "max_new_tokens": 300,
                    "temperature": 0.3,
                    "return_full_text": False,
                },
            }
            
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(url, headers=headers, json=payload)
            
            if response.status_code != 200:
                logger.error(f"HF API error: {response.status_code} - {response.text}")
                return self._generate_demo_response(user_query, context)
            
            data = response.json()
            
            # Parse response
            if isinstance(data, list) and data:
                return data[0].get("generated_text", "").strip()
            if isinstance(data, dict):
                return data.get("generated_text", data.get("message", "")).strip()
            
            logger.error(f"Unexpected HF response format: {data}")
            return self._generate_demo_response(user_query, context)
            
        except Exception as e:
            logger.error(f"Error querying Hugging Face API: {e}")
            return self._generate_demo_response(user_query, context)

    def query(self, user_query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Synchronous wrapper for query (for compatibility).
        Note: This will use demo mode since we can't run async here.
        """
        return self._generate_demo_response(user_query, context)

    def _generate_demo_response(self, user_query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate a demo response based on common CCTV security questions.
        """
        query_lower = user_query.lower()
        
        # Context-aware responses
        if context:
            device_info = f"**Device**: {context.get('vendor', 'Unknown')} {context.get('model', 'Unknown')} at {context.get('ip_address', 'Unknown')}"
            vuln_count = context.get('vuln_count', 0)
            
            if vuln_count > 0:
                return f"""**[AI Security Assistant - Demo Mode]**

{device_info}

**Security Assessment:**
This device has **{vuln_count} vulnerabilities** detected. Here's what you should do:

**Immediate Actions:**
1. **Isolate the Device**: Disconnect from the internet or place on isolated VLAN
2. **Change Credentials**: Update default passwords to strong, unique credentials
3. **Update Firmware**: Check vendor website for latest security patches
4. **Network Segmentation**: Ensure CCTV devices are on separate network segment

**Long-term Hardening:**
- Disable unused services and ports
- Enable encryption for video streams (HTTPS/TLS)
- Implement network access controls (firewall rules)
- Regular security audits and monitoring

*To enable full AI capabilities with real-time threat intelligence, configure the Hugging Face API key in your .env file.*"""
        
        # Generic security advice based on keywords
        if any(word in query_lower for word in ['vulnerability', 'vuln', 'cve', 'exploit']):
            return """**[AI Security Assistant - Demo Mode]**

**Common CCTV Vulnerabilities:**

1. **Default Credentials** - Most critical issue
   - Mitigation: Change all default passwords immediately
   
2. **Outdated Firmware** - Contains known CVEs
   - Mitigation: Regular firmware updates from vendor
   
3. **Exposed Management Interfaces** - Direct internet access
   - Mitigation: Use VPN or restrict access by IP
   
4. **Weak Encryption** - Unencrypted video streams
   - Mitigation: Enable HTTPS/TLS for all communications

*For device-specific analysis, select a device from your scan results.*"""
        
        elif any(word in query_lower for word in ['secure', 'harden', 'protect', 'mitigation']):
            return """**[AI Security Assistant - Demo Mode]**

**CCTV Security Hardening Checklist:**

✅ **Authentication:**
- Change default credentials
- Use strong passwords (12+ characters)
- Enable two-factor authentication if available

✅ **Network Security:**
- Place cameras on isolated VLAN
- Disable UPnP and port forwarding
- Use VPN for remote access

✅ **Firmware & Updates:**
- Keep firmware up to date
- Subscribe to vendor security advisories
- Test updates in staging first

✅ **Monitoring:**
- Enable logging and SIEM integration
- Monitor for unauthorized access attempts
- Regular security scans

*Configure HF_API_KEY for personalized recommendations.*"""
        
        elif any(word in query_lower for word in ['port', 'rtsp', 'onvif', 'service']):
            return """**[AI Security Assistant - Demo Mode]**

**Common CCTV Ports & Services:**

- **Port 554 (RTSP)**: Real-Time Streaming Protocol
  - Risk: Often exposed without authentication
  - Fix: Require authentication, use RTSPS (TLS)

- **Port 80/443 (HTTP/HTTPS)**: Web interface
  - Risk: Default credentials, outdated software
  - Fix: Strong passwords, HTTPS only, latest firmware

- **Port 8000/8080**: Alternative web ports
  - Risk: Often forgotten and unsecured
  - Fix: Disable if unused, or secure like port 80

- **Port 37777**: DVR/NVR control
  - Risk: Proprietary protocols with vulnerabilities
  - Fix: Firewall from internet, VPN access only

*For detailed port analysis, run a network scan.*"""
        
        else:
            return """**[AI Security Assistant - Demo Mode]**

Hello! I'm your AI Security Assistant for CCTV vulnerability assessment.

**I can help you with:**
- Vulnerability analysis and risk assessment
- Security hardening recommendations
- Mitigation strategies for specific devices
- Best practices for CCTV network security

**How to use:**
1. Run a network scan to discover devices
2. Click on a device to get context-aware advice
3. Ask specific questions about vulnerabilities or security

**Example questions:**
- "How do I secure this camera?"
- "What are the risks of exposed RTSP ports?"
- "How to fix default credentials?"

*Note: Running in demo mode. Configure HF_API_KEY in .env for full AI capabilities.*"""

# Global instance
try:
    ai_assistant = AIAssistant()
    logger.info("AI Assistant instance created successfully")
except Exception as e:
    logger.error(f"Failed to create AI Assistant instance: {e}")
    # Create a dummy instance that always returns error messages
    class DummyAssistant:
        def query(self, *args, **kwargs):
            return "AI Assistant is currently unavailable. Please check configuration."
        async def query_async(self, *args, **kwargs):
            return "AI Assistant is currently unavailable. Please check configuration."
        def build_index_from_docs(self, *args, **kwargs):
            pass
    ai_assistant = DummyAssistant()
