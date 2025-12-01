"""
SankalpAI Assistant - RAG-powered chatbot for CCTV security
Integrates Chroma DB for semantic search over device scan results.
"""

import os
import logging
import httpx
from typing import List, Dict, Any, Optional
from datetime import datetime

from core.config import get_settings
from core.db import get_database
from utils.rag_builder import RAGDocumentBuilder

logger = logging.getLogger(__name__)

# Chroma DB imports
try:
    import chromadb
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    logger.warning("ChromaDB not installed. RAG features will be limited.")

# Sentence transformers for embeddings
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence-transformers not installed. Using fallback embeddings.")


class SankalpAIAssistant:
    """
    SankalpAI Assistant with RAG capabilities.
    Uses Chroma DB for semantic search over device scan data.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.use_demo_mode = not self.settings.hf_api_key
        self.chroma_client = None
        self.collection = None
        self.embedding_model = None
        
        if self.use_demo_mode:
            logger.warning("SankalpAI running in DEMO MODE (no HF_API_KEY)")
        else:
            logger.info("SankalpAI initialized with Hugging Face API")
        
        # Initialize Chroma DB
        self._initialize_chroma()
    
    def _initialize_chroma(self):
        """Initialize Chroma DB client and collection."""
        if not CHROMA_AVAILABLE:
            logger.warning("Chroma DB not available. RAG features disabled.")
            return
        
        try:
            # Initialize embedding model
            if SENTENCE_TRANSFORMERS_AVAILABLE:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("Loaded sentence-transformers embedding model")
            
            # Initialize Chroma client with current API
            persist_dir = os.path.join(os.path.dirname(__file__), '..', '.chromadb')
            os.makedirs(persist_dir, exist_ok=True)
            
            # Use PersistentClient (current API)
            self.chroma_client = chromadb.PersistentClient(path=persist_dir)
            
            # Get or create collection
            try:
                self.collection = self.chroma_client.get_collection("cctv_devices")
                logger.info("Loaded existing Chroma collection 'cctv_devices'")
            except Exception:
                self.collection = self.chroma_client.create_collection(
                    name="cctv_devices",
                    metadata={"description": "CCTV device scan results"}
                )
                logger.info("Created new Chroma collection 'cctv_devices'")
        
        except Exception as e:
            logger.error(f"Failed to initialize Chroma DB: {e}")
            self.chroma_client = None
            self.collection = None
    
    async def build_index_from_db(self, force_rebuild: bool = False) -> Dict[str, Any]:
        """
        Build or update RAG index from MongoDB device data.
        
        Args:
            force_rebuild: If True, clear and rebuild entire index
            
        Returns:
            Status dictionary with indexing results
        """
        if not self.collection:
            return {"status": "error", "message": "Chroma DB not available"}
        
        try:
            db = await get_database()
            
            # Fetch all devices from MongoDB devices collection
            devices_cursor = db.devices.find({})
            devices = await devices_cursor.to_list(length=None)
            
            # Also fetch from Details collection (primary source)
            details_cursor = db.Details.find({})
            details_devices = await details_cursor.to_list(length=None)
            
            if details_devices:
                logger.info(f"Found {len(details_devices)} devices in Details collection")
                devices.extend(details_devices)
            
            if not devices:
                # Try fetching from ALL scan results if other collections are empty
                logger.info("No devices in 'devices' or 'Details' collections, checking scan_results...")
                
                all_devices = []
                scan_results_cursor = db.scan_results.find({})
                scan_results_list = await scan_results_cursor.to_list(length=None)
                
                logger.info(f"Found {len(scan_results_list)} scan results")
                
                for scan_result in scan_results_list:
                    if 'devices' in scan_result and scan_result['devices']:
                        # Add devices from this scan
                        scan_devices = scan_result['devices']
                        logger.info(f"Scan {scan_result.get('_id')}: {len(scan_devices)} devices")
                        all_devices.extend(scan_devices)
                
                devices = all_devices
                logger.info(f"Total devices extracted from scans: {len(devices)}")
            
            if not devices:
                return {
                    "status": "warning",
                    "message": "No devices found in database",
                    "indexed_count": 0
                }
            
            logger.info(f"Total devices to index: {len(devices)}")
            
            # Build RAG documents
            rag_docs = RAGDocumentBuilder.build_from_devices(devices)
            
            if force_rebuild:
                # Clear existing collection
                try:
                    self.chroma_client.delete_collection("cctv_devices")
                    self.collection = self.chroma_client.create_collection(
                        name="cctv_devices",
                        metadata={"description": "CCTV device scan results"}
                    )
                    logger.info("Cleared and recreated Chroma collection")
                except Exception as e:
                    logger.error(f"Error clearing collection: {e}")
            
            # Index documents
            ids = [doc['id'] for doc in rag_docs]
            documents = [doc['content'] for doc in rag_docs]
            metadatas = [doc['metadata'] for doc in rag_docs]
            
            # Generate embeddings if model available
            embeddings = None
            if self.embedding_model:
                embeddings = self.embedding_model.encode(documents).tolist()
            
            # Upsert to Chroma
            if embeddings:
                self.collection.upsert(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas,
                    embeddings=embeddings
                )
            else:
                self.collection.upsert(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas
                )
            
            logger.info(f"Indexed {len(rag_docs)} documents into Chroma DB")
            
            return {
                "status": "success",
                "message": f"Successfully indexed {len(rag_docs)} devices",
                "indexed_count": len(rag_docs),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error building RAG index: {e}")
            return {
                "status": "error",
                "message": str(e),
                "indexed_count": 0
            }
    
    def retrieve_context(
        self,
        query: str,
        device_id: Optional[str] = None,
        k: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context from RAG index.
        
        Args:
            query: User query
            device_id: Optional device ID to filter results
            k: Number of results to retrieve
            
        Returns:
            List of retrieved documents with metadata
        """
        if not self.collection:
            logger.warning("Chroma collection not available for retrieval")
            return []
        
        try:
            # Query Chroma
            if device_id:
                results = self.collection.query(
                    query_texts=[query],
                    n_results=k,
                    where={"device_id": device_id}
                )
            else:
                results = self.collection.query(
                    query_texts=[query],
                    n_results=k
                )
            
            # Format results
            docs = []
            if results and 'documents' in results and results['documents']:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i] if results.get('metadatas') else {}
                    docs.append({
                        "content": doc,
                        "metadata": metadata
                    })
            
            logger.info(f"Retrieved {len(docs)} documents for query: {query[:50]}...")
            return docs
        
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return []
    
    async def query_async(
        self,
        user_query: str,
        context: Optional[Dict[str, Any]] = None,
        device_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Query the assistant with RAG context.
        
        Args:
            user_query: User's question
            context: Optional device context
            device_id: Optional device ID for filtering
            
        Returns:
            Response dictionary with answer and sources
        """
        # Retrieve RAG context
        rag_docs = self.retrieve_context(user_query, device_id=device_id, k=4)
        
        # Build context string
        context_str = ""
        if context:
            context_str = f"""
CURRENT DEVICE CONTEXT:
- IP: {context.get('ip_address', 'Unknown')}
- Vendor: {context.get('vendor', 'Unknown')}
- Model: {context.get('model', 'Unknown')}
- Vulnerabilities: {context.get('vuln_count', 0)}
"""
        
        # Add RAG retrieved context
        if rag_docs:
            retrieved_text = "\n\n".join([
                f"[{doc['metadata'].get('device_id', 'unknown')}] {doc['content']}"
                for doc in rag_docs
            ])
            context_str += f"\n\nRETRIEVED DEVICE DATA:\n{retrieved_text}"
        
        # Build prompt
        full_prompt = f"""You are SankalpAI, a concise CCTV vulnerability assistant.

GUIDELINES:
1. Start with a 1-line direct answer
2. Cite evidence from the provided context
3. List top 3 risk drivers when explaining vulnerabilities
4. DO NOT invent facts outside the context
5. Focus on actionable security recommendations

{context_str}

USER QUESTION: {user_query}
"""

        try:
            if not self.use_demo_mode and self.settings.hf_api_key:
                # Construct API URL correctly
                api_url = self.settings.hf_api_url
                if not api_url.endswith(self.settings.hf_model):
                     api_url = f"{api_url}/{self.settings.hf_model}"

                async with httpx.AsyncClient(timeout=5.0) as client:
                    response = await client.post(
                        api_url,
                        headers={"Authorization": f"Bearer {self.settings.hf_api_key}"},
                        json={"inputs": full_prompt}
                    )
                    
                    if response.status_code != 200:
                        logger.warning(f"HF API Error {response.status_code}: {response.text}")
                        # Fallback to demo response on error
                        return {
                            "response": self._generate_demo_response(user_query, context, rag_docs),
                            "sources": [doc.get('metadata', {}) for doc in rag_docs] if rag_docs else [],
                            "context_used": bool(context or rag_docs)
                        }

                    data = response.json()
            
                response_text = ""
                if isinstance(data, dict):
                    response_text = data.get("generated_text", "").strip()
                elif isinstance(data, list) and len(data) > 0:
                    response_text = data[0].get("generated_text", "").strip()
                
                return {
                    "response": response_text,
                    "sources": [doc.get('metadata', {}) for doc in rag_docs] if rag_docs else [],
                    "context_used": bool(context or rag_docs)
                }
            
            # Demo mode
            return {
                "response": self._generate_demo_response(user_query, context, rag_docs),
                "sources": [doc.get('metadata', {}) for doc in rag_docs] if rag_docs else [],
                "context_used": bool(context or rag_docs)
            }
        
        except Exception as e:
            logger.error(f"Error querying HF API: {e}")
            return {
                "response": self._generate_demo_response(user_query, context, rag_docs),
                "sources": [doc.get('metadata', {}) for doc in rag_docs] if rag_docs else [],
                "context_used": bool(context or rag_docs)
            }
    
    def _generate_demo_response(
        self,
        query: str,
        context: Optional[Dict] = None,
        rag_docs: Optional[List[Dict]] = None
    ) -> str:
        """Generate demo response using RAG context if available."""
        query_lower = query.lower()
        
        # Check if query is asking about a specific IP address
        import re
        ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        ip_matches = re.findall(ip_pattern, query)
        
        if ip_matches and rag_docs:
            # User is asking about a specific IP
            target_ip = ip_matches[0]
            
            # Find the device in RAG docs
            for doc in rag_docs:
                metadata = doc.get('metadata', {})
                if metadata.get('ip_address') == target_ip:
                    # Found the device!
                    response = f"""**[SankalpAI - RAG Mode]**

**Device Information: {target_ip}**

**Location:**
- City: {metadata.get('city', 'Unknown')}
- Region: {metadata.get('region', 'Unknown')}
- Country: {metadata.get('country', 'Unknown')}

**Network:**
- ISP: {metadata.get('isp', 'Unknown')}
- Organization: {metadata.get('organization', 'Unknown')}
- ASN: {metadata.get('asn', 'Unknown')}
- Port: {metadata.get('port', 'Unknown')}
- Protocol: {metadata.get('protocol', 'Unknown')}

**Security Status:**
- Vulnerabilities: {metadata.get('vuln_count', 0)}
- Product: {metadata.get('product') or 'Not detected'}
- Version: {metadata.get('version') or 'Unknown'}
- Tags: {metadata.get('tags', 'None')}
- Honeypot: {metadata.get('is_honeypot', 'Unknown')}

**Last Updated:** {metadata.get('last_update', 'Unknown')}

"""
                    # Build recommendations based on vulnerability count
                    if metadata.get('vuln_count', 0) > 0:
                        recommendations = f"""**[WARNING] Recommendations:**
- Review and patch {metadata.get('vuln_count')} vulnerabilities
- Update to latest firmware version
- Restrict network access"""
                    else:
                        recommendations = """**[OK] Status:**
- No known vulnerabilities detected
- Continue monitoring
- Keep firmware updated"""
                    
                    return response + recommendations + "\n\n*Source: Device scan data from Details collection*"
            
            # IP not found in retrieved docs
            return f"""**[SankalpAI]**

I searched for device **{target_ip}** but couldn't find detailed information in the retrieved context.

**Possible reasons:**
- Device may not be in the indexed database
- IP address might be incorrect
- Device data hasn't been scanned yet

**Try:**
- Run a network scan to discover devices
- Check if the IP address is correct
- Ask about devices by location or vendor instead"""
        
        # If we have RAG docs, use them for context-aware response
        if rag_docs:
            device_count = len(rag_docs)
            vuln_devices = [d for d in rag_docs if d['metadata'].get('vuln_count', 0) > 0]
            
            keywords = ['vulnerable', 'risk', 'critical', 'devices', 'security', 'status']
            if any(k in query_lower for k in keywords):
                if not vuln_devices:
                    return f"""**[SankalpAI - RAG Mode]**

✅ **Good News:** No vulnerable devices found out of {device_count} scanned devices in the current context.

**Status:**
- All retrieved devices appear secure based on current data.
- Continue monitoring for new threats.

**Context:**
- Scanned {device_count} devices
- 0 Critical/High vulnerabilities detected"""

                return f"""**[SankalpAI - RAG Mode]**

Found {len(vuln_devices)} vulnerable devices out of {device_count} scanned:

**Top Concerns:**
{chr(10).join([f"- {d['metadata'].get('device_id')}: {d['metadata'].get('vuln_count', 0)} vulnerabilities" for d in vuln_devices[:3]])}

**Recommended Actions:**
1. Prioritize devices with 10+ vulnerabilities
2. Update firmware on all affected devices
3. Implement network segmentation

*Sources: {', '.join([d['metadata'].get('device_id', 'Unknown') for d in vuln_devices[:3]])}*"""
        
        # Context-aware response
        if context:
            vuln_count = context.get('vuln_count', 0)
            device_id = context.get('ip_address', 'this device')
            
            if vuln_count > 0:
                return f"""**[SankalpAI - Demo Mode]**

**Device {device_id}** has **{vuln_count} vulnerabilities**.

**Immediate Actions:**
1. Isolate from internet
2. Change default credentials
3. Update firmware
4. Enable encryption

**Risk Drivers:**
- Outdated firmware version
- Exposed management interface
- Weak authentication

*Enable HF_API_KEY for AI-powered analysis*"""
        
        # Generic responses
        if 'secure' in query_lower or 'harden' in query_lower:
            return """**[SankalpAI]**

**CCTV Security Checklist:**

✅ **Authentication:** Strong passwords, 2FA
✅ **Network:** VLAN isolation, VPN access
✅ **Firmware:** Regular updates, vendor advisories
✅ **Monitoring:** Logging, SIEM integration

*Run a scan to get device-specific recommendations*"""
        
        return """**[SankalpAI]**

I'm your AI security assistant for CCTV vulnerability assessment.

**Ask me about:**
- Device vulnerabilities and risks
- Security hardening steps
- Network security best practices

**Tip:** Run a network scan first for detailed device analysis."""


# Global instance
try:
    sankalp_assistant = SankalpAIAssistant()
    logger.info("SankalpAI Assistant initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize SankalpAI: {e}")
    # Create dummy instance
    class DummyAssistant:
        async def query_async(self, *args, **kwargs):
            return {
                "response": "SankalpAI is currently unavailable. Please check configuration.",
                "sources": [],
                "context_used": False
            }
        async def build_index_from_db(self, *args, **kwargs):
            return {"status": "error", "message": "Service unavailable"}
    
    sankalp_assistant = DummyAssistant()
