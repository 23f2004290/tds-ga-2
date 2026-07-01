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


class InvoiceResponse(BaseModel):
    vendor: str
    amount: float
    currency: str
    date: str


def regex_extract(text: str) -> dict:
    """Reliable regex extraction — works without any LLM."""
    # Date: YYYY-MM-DD
    date_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", text)
    date = date_match.group(1) if date_match else ""

    # Currency — explicit 3-letter code beats symbol
    currency_match = re.search(r"\b(USD|EUR|GBP)\b", text, re.IGNORECASE)
    if currency_match:
        currency = currency_match.group(1).upper()
    elif "$" in text:
        currency = "USD"
    elif "€" in text:
        currency = "EUR"
    elif "£" in text:
        currency = "GBP"
    else:
        currency = "USD"

    # Amount — prefer numbers near invoice/total/due keywords
    amount = 0.0
    for pat in [
        r"(?:total|amount|due|invoice|price|fee|cost)[^\d$£€]*[\$£€]?([\d,]+\.?\d*)",
        r"[\$£€]([\d,]+\.?\d*)",
        r"([\d,]+\.?\d*)\s*(?:USD|EUR|GBP)",
        r"([\d,]+\.\d{2})\b",
    ]:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            try:
                v = float(m.group(1).replace(",", ""))
                if v > 0:
                    amount = v
                    break
            except ValueError:
                pass

    # Vendor — look for "from / vendor / company" label then capitalized name
    vendor = ""
    for pat in [
        r"(?:from|vendor|supplier|company|bill\s+from|invoice\s+from|issued\s+by|seller)[:\s]+([A-Za-z0-9][A-Za-z0-9\-\s\.&,]+?)(?:\n|$|\.|,\s|\d)",
        r"([A-Z][A-Za-z0-9\-]+(?:[\s\-][A-Z][A-Za-z0-9\-]+)*(?:\s+(?:Inc|Ltd|Corp|LLC|Industries|Co|Company|Group|Services)\.?))",
    ]:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            vendor = m.group(1).strip().strip(".,")
            break

    return {"vendor": vendor, "amount": amount, "currency": currency, "date": date}


async def llm_extract(text: str) -> dict | None:
    """Call local Ollama; return None if unavailable."""
    prompt = (
        "Extract invoice fields from the text below.\n"
        "Return ONLY a JSON object with keys: vendor, amount, currency, date.\n"
        "currency must be 3-letter uppercase (USD, EUR, GBP).\n"
        "date must be YYYY-MM-DD.\n"
        "Return ONLY the JSON, no markdown, no explanation.\n\n"
        f"Text:\n{text}\n\nJSON:"
    )
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                OLLAMA_URL,
                json={"model": MODEL, "messages": [{"role": "user", "content": prompt}], "stream": False},
            )
            resp.raise_for_status()
            content = resp.json()["message"]["content"].strip()
            m = re.search(r"\{[^{}]+\}", content, re.DOTALL)
            if m:
                parsed = json.loads(m.group())
                return {
                    "vendor": str(parsed.get("vendor", "")),
                    "amount": float(parsed.get("amount", 0)),
                    "currency": str(parsed.get("currency", "USD")).upper()[:3],
                    "date": str(parsed.get("date", "")),
                }
    except Exception:
        pass
    return None


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/extract", response_model=InvoiceResponse)
async def extract(body: ExtractRequest):
    text = (body.text or "").strip()
    if len(text) < 3:
        return JSONResponse(status_code=422, content={"error": "Input too short"})

    # Try LLM first; fall back to regex (works without Ollama)
    result = await llm_extract(text)
    if result is None:
        result = regex_extract(text)

    return result
