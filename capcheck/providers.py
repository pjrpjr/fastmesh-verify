"""Provider probes. Stdlib only: urllib.request + json."""
import json, time, urllib.request, urllib.error

TIMEOUT = 20

def _req(url, headers=None, data=None, method="GET"):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            body = r.read()
            return {"ok": True, "status": r.status, "ms": int((time.time()-t0)*1000),
                    "body": body, "headers": dict(r.headers)}
    except urllib.error.HTTPError as e:
        body = e.read()
        return {"ok": False, "status": e.code, "ms": int((time.time()-t0)*1000),
                "body": body, "headers": dict(e.headers or {})}
    except Exception as e:
        return {"ok": False, "status": 0, "ms": int((time.time()-t0)*1000),
                "body": str(e).encode(), "headers": {}}

def _json(body):
    try: return json.loads(body.decode("utf-8", "replace"))
    except Exception: return None

def probe_openai(base, key, model="gpt-4o-mini"):
    h = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    r = _req(f"{base.rstrip('/')}/models", h)
    d = _json(r["body"])
    models = [m.get("id") for m in (d or {}).get("data", [])] if isinstance(d, dict) else []
    return {"provider": "openai", "alive": r["ok"], "status": r["status"], "latency_ms": r["ms"],
            "models": models[:50], "model_count": len(models),
            "error": None if r["ok"] else (d or {}).get("error", {}).get("message") if isinstance(d, dict) else str(r["body"][:200])}

def probe_gemini(key, model="gemini-2.5-flash"):
    h = {"x-goog-api-key": key}
    r = _req(f"https://generativelanguage.googleapis.com/v1beta/models", h)
    d = _json(r["body"])
    models = [m.get("name","").split("/")[-1] for m in (d or {}).get("models", [])] if isinstance(d, dict) else []
    return {"provider": "gemini", "alive": r["ok"], "status": r["status"], "latency_ms": r["ms"],
            "models": models[:50], "model_count": len(models),
            "error": None if r["ok"] else str((d or {}).get("error", {}).get("message", r["body"][:200]))}

def probe_anthropic(key, model="claude-3-5-haiku-20241022"):
    h = {"x-api-key": key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"}
    body = json.dumps({"model": model, "max_tokens": 1, "messages": [{"role": "user", "content": "hi"}]}).encode()
    r = _req("https://api.anthropic.com/v1/messages", h, body, "POST")
    d = _json(r["body"]) or {}
    return {"provider": "anthropic", "alive": r["ok"], "status": r["status"], "latency_ms": r["ms"],
            "models": [model], "model_count": 1 if r["ok"] else 0,
            "error": None if r["ok"] else str(d.get("error", {}).get("message", r["body"][:200]))}

def probe_transit(base, key):
    """OpenAI-compatible relay (中转站): same probe, different base."""
    out = probe_openai(base, key)
    out["provider"] = "relay"
    out["base"] = base
    return out
