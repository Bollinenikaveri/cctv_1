"""AI assistant leveraging Hugging Face inference API."""

from __future__ import annotations

import httpx
from fastapi import HTTPException

from core.config import get_settings


async def generate_response(prompt: str) -> str:
    settings = get_settings()
    
    # Mock fallback if API key is not configured
    if not settings.hf_api_key:
        return (
            "**[DEMO MODE]** AI Assistant is running in simulation mode because `HF_API_KEY` is not configured.\n\n"
            "Based on your input, here is a simulated mitigation strategy:\n\n"
            "1. **Isolate the Device**: Immediately disconnect the compromised device from the internet to prevent further unauthorized access.\n"
            "2. **Change Credentials**: Update the default passwords to strong, unique credentials for all accounts on the device.\n"
            "3. **Update Firmware**: Check the vendor's website for the latest firmware updates and apply them to patch known vulnerabilities.\n"
            "4. **Network Segmentation**: Place IoT devices on a separate VLAN to isolate them from critical network assets.\n\n"
            "*To enable real AI insights, please configure the Hugging Face API key in your .env file.*"
        )

    url = f"{settings.hf_api_url}/{settings.hf_model}"
    headers = {
        "Authorization": f"Bearer {settings.hf_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 256,
            "temperature": 0.2,
            "return_full_text": False,
        },
    }
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(url, headers=headers, json=payload)
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail=f"AI service unavailable: {response.text}")
    data = response.json()
    if isinstance(data, list) and data:
        return data[0].get("generated_text", "").strip()
    if isinstance(data, dict):
        return data.get("generated_text", data.get("message", "")).strip()
    raise HTTPException(status_code=502, detail="Unexpected AI response")



