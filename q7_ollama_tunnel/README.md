# Q7 — Expose Local LLM via Tunnel

## Setup

```bash
# 1. Install Ollama from https://ollama.com
# 2. Pull a model (llama3.2 is small and fast)
ollama pull llama3.2

# 3. Allow all CORS origins (required so the exam page can reach it)
set OLLAMA_ORIGINS=*      # Windows CMD
$env:OLLAMA_ORIGINS="*"   # PowerShell
ollama serve

# 4. Install cloudflared from https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
cloudflared tunnel --url http://localhost:11434

# 5. Submit as JSON:
# {"url": "https://<your-tunnel>.trycloudflare.com/v1/chat/completions", "model": "llama3.2"}
```

## Verify it works

```bash
curl -X POST http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"llama3.2","messages":[{"role":"user","content":"Say HELLO"}],"stream":false}'
```
