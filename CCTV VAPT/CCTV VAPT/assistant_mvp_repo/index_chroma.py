# index_chroma.py
# Indexes rag_docs_devices.jsonl into a local Chroma collection.
import os, json
from chromadb import Client
from chromadb.config import Settings

# choose embedding backend:
OPENAI = bool(os.getenv('OPENAI_API_KEY'))

if OPENAI:
    from chromadb.utils import embedding_functions
    ef = embedding_functions.OpenAIEmbeddingFunction(api_key=os.getenv('OPENAI_API_KEY'), model_name="text-embedding-3-small")
else:
    # simple fallback: use document text as "embedding" via dummy wrapper if sentence-transformers not available.
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        def embed_fn(texts):
            return model.encode(texts).tolist()
        class LocalEF:
            def __call__(self, texts):
                return embed_fn(texts)
        ef = LocalEF()
    except Exception as e:
        ef = None
        print("Warning: No embedding backend available. Install OPENAI_API_KEY or sentence-transformers for real embeddings.")

client = Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=".chromadb"))
# create or get collection
try:
    col = client.create_collection(name="cctv_devices", embedding_function=ef)
except Exception:
    col = client.get_collection(name="cctv_devices")

docs = [json.loads(l) for l in open('rag_docs_devices.jsonl','r',encoding='utf-8').read().splitlines()]
ids = [d['id'] for d in docs]
documents = [d['content'] for d in docs]
metadatas = [d['metadata'] for d in docs]

col.upsert(ids=ids, documents=documents, metadatas=metadatas)
client.persist()
print(f"Indexed {len(ids)} documents into Chroma collection 'cctv_devices'")
