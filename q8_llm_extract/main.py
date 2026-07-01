import json
import re

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExtractRequest(BaseModel):
    text: str


PROMPT_TEMPLATE = """Extract invoice information from the text below and return ONLY a JSON object.

Required fields:
- vendor: string — company or vendor name
- amount: number — total amount due (numeric only, no currency symbol)
- currency: string — 3-letter uppercase currency code (USD, EUR, GBP, etc.)
- date: string — payment due date in YYYY-MM-DD format

Return ONLY valid JSON, no explanation, no markdown fences.

[USER INPUT BEGIN]
{text}
[USER INPUT END]

JSON:"""


@app.post("/extract")
async def extract(body: ExtractRequest):
    text = (body.text or "").strip()
    if len(text) < 3:
        return JSONResponse(status_code=422, content={"error": "Input too short"})

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "messages": [{"role": "user", "content": PROMPT_TEMPLATE.format(text=text)}],
                    "stream": False,
                },
            )
            resp.raise_for_status()
            content = resp.json()["message"]["content"].strip()

        # Extract first JSON object from the response
        match = re.search(r"\{[^{}]+\}", content, re.DOTALL)
        if not match:
            raise ValueError("No JSON found in LLM response")

        parsed = json.loads(match.group())
        return {
            "vendor": str(parsed.get("vendor", "")),
            "amount": float(parsed.get("amount", 0)),
            "currency": str(parsed.get("currency", "USD")).upper()[:3],
            "date": str(parsed.get("date", "")),
        }
    except Exception as e:
        return JSONResponse(status_code=422, content={"error": str(e)})
