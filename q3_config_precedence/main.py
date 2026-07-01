from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Layer 1: hardcoded defaults
DEFAULTS = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}

# Layer 2: config.development.yaml
YAML_LAYER = {
    "port": 8005,
    "log_level": "warning",
    "api_key": "key-v5su47m4zr",
}

# Layer 3: .env file (APP_DEBUG=true)
DOTENV_LAYER = {
    "debug": True,
}

# Layer 4: OS env vars (APP_PORT=8751, APP_WORKERS=6, APP_DEBUG=false, APP_API_KEY=...)
OS_ENV_LAYER = {
    "port": 8751,
    "workers": 6,
    "debug": False,
    "api_key": "key-s2xyvnz4tf",
}


def coerce(key: str, value: str):
    if key in ("port", "workers"):
        return int(value)
    if key == "debug":
        return str(value).lower() in ("true", "1", "yes", "on")
    return str(value)


@app.get("/effective-config")
async def effective_config(request: Request):
    config: dict = dict(DEFAULTS)
    config.update(YAML_LAYER)
    config.update(DOTENV_LAYER)
    config.update(OS_ENV_LAYER)

    # Layer 5: CLI overrides from ?set=key=value query params (highest precedence)
    for param in request.query_params.getlist("set"):
        if "=" in param:
            k, v = param.split("=", 1)
            config[k] = coerce(k, v)

    config["api_key"] = "****"
    return config
