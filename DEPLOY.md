# TDS GA2 — Deployment Guide

## Questions 1, 2, 3, 5, 6, 9, 10 — Deploy to Render (free)

1. Create a free account at https://render.com
2. Click **New → Web Service**
3. Connect your GitHub repo (push the question folder as a repo root, or use "Deploy from existing code")
4. Set:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Deploy and copy the `https://your-service.onrender.com` URL.

**Alternative: Railway** — same approach, also free tier.

---

## Question 4 — Docker Compose + Local Tunnel

```bash
cd q4_compose_redis

# Start Redis + API
docker compose up -d --build

# Expose via Cloudflare tunnel (download from https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/)
cloudflared tunnel --url http://localhost:8000
```
Paste the `trycloudflare.com` URL as your answer.

---

## Questions 7 & 8 — Local Ollama + Tunnel

```bash
# Install Ollama from https://ollama.com
ollama pull llama3.2

# Start with CORS open
$env:OLLAMA_ORIGINS="*"   # PowerShell
ollama serve               # runs on port 11434

# Q7: expose Ollama directly
cloudflared tunnel --url http://localhost:11434
# Answer: {"url": "https://<tunnel>/v1/chat/completions", "model": "llama3.2"}

# Q8: run FastAPI wrapper (in q8_llm_extract/)
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001
cloudflared tunnel --url http://localhost:8001
# Answer: https://<tunnel>/extract
```

---

## Email used: 23f2004290@ds.study.iitm.ac.in

## Answer Table

| Q  | What to submit |
|----|----------------|
| 1  | Base URL (e.g. `https://q1.onrender.com`) |
| 2  | Full path `https://q2.onrender.com/verify` |
| 3  | Full path `https://q3.onrender.com/effective-config` |
| 4  | Tunnel base URL (e.g. `https://abc.trycloudflare.com`) |
| 5  | Full path `https://q5.onrender.com/analytics` |
| 6  | Base URL `https://q6.onrender.com` |
| 7  | JSON `{"url":"...","model":"llama3.2"}` |
| 8  | Full path `.../extract` |
| 9  | Base URL `https://q9.onrender.com` |
| 10 | Base URL `https://q10.onrender.com` |
