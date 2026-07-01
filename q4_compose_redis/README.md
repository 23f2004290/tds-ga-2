# Q4 — Run locally with Docker Compose + Tunnel

```bash
# 1. Start the stack
docker compose up -d --build

# 2. Expose via Cloudflare tunnel (install cloudflared first)
cloudflared tunnel --url http://localhost:8000

# OR use localtunnel
npx localtunnel --port 8000

# Paste the tunnel URL as the answer.
```
