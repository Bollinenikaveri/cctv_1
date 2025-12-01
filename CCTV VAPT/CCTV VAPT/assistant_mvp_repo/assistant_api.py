# assistant_api.py
# Minimal FastAPI assistant service that retrieves from Chroma and calls an LLM (placeholder).
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
import os, time, json
from chromadb import Client
from chromadb.config import Settings

app = FastAPI(title='SecAI Assistant API')

# Chroma client (must match index step)
client = Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=".chromadb"))
try:
    col = client.get_collection("cctv_devices")
except Exception as e:
    col = client.create_collection(name="cctv_devices")

class ChatRequest(BaseModel):
    user_id: str
    message: str
    device_id: str = None

def retrieve_context(query, device_id=None, k=4):
    try:
        if device_id:
            results = col.query(query_texts=[query], n_results=k, where={"device_id": device_id})
        else:
            results = col.query(query_texts=[query], n_results=k)
    except Exception as e:
        # fallback simple search by metadata when chroma query fails
        return []
    docs = []
    for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
        docs.append({"content": doc, "metadata": meta})
    return docs

def llm_call(system_prompt, user_prompt):
    # Placeholder LLM call.
    # Replace this with your OpenAI or other model call.
    # Example (OpenAI): use openai.ChatCompletion.create(...) with system and user messages.
    # For now return an echo using the user prompt and short summary.
    summary = user_prompt[:400].replace('\n',' ')
    return f"[DUMMY LLM RESPONSE] {summary}\n\nNote: Replace llm_call() with a real LLM invocation."

@app.post('/chat')
async def chat(req: ChatRequest):
    ctx = retrieve_context(req.message, device_id=req.device_id, k=4)
    retrieved_text = "\n\n".join([f"[{d['metadata'].get('device_id')}] {d['content']}" for d in ctx])
    system_prompt = ("You are SecAI, a concise CCTV vulnerability assistant. Start with a 1-line answer, cite up to 3 evidence lines from the provided context, and show top 3 drivers when explaining risk. Do not invent facts outside the context.")
    user_prompt = f"Context:\n{retrieved_text}\n\nUser: {req.message}\nAssistant:"
    out = llm_call(system_prompt, user_prompt)
    sources = [d['metadata'] for d in ctx]
    return {"response": out, "sources": sources}

@app.post('/action/run_scan')
async def run_scan(payload: dict):
    # In production: validate JWT and user role, then trigger scanner job.
    job_id = f"scan-{int(time.time())}"
    return {"job_id": job_id, "status": "scheduled"}

@app.post('/action/create_ticket')
async def create_ticket(payload: dict):
    ticket_id = f"TICKET-{int(time.time())}"
    return {"ticket_id": ticket_id, "status": "created"}
