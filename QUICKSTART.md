# 5-minute quickstart

No account, no API key needed for the first two commands.

## 1. Install

```bash
pip install "git+https://github.com/pjrpjr/fastmesh-verify.git"
```

## 2. See it work (no key required)

Point it at a keyless OpenAI-compatible endpoint — it will report ALIVE with a measured latency:

```bash
capcheck key --kind relay --key no-key-needed --base https://text.pollinations.ai/openai
```

Real output, 2026-12-12:

```
[ALIVE] relay status=200 259ms models=1
```

## 3. See it catch a dead credential

```bash
capcheck key --kind gemini --key AIzaINVALID
```

```
[DEAD] gemini status=400 1009ms models=0
       error: API key not valid. Please pass a valid API key.
```

Exit code is `2` — that is the whole point: a pipeline can gate on it.

## 4. Batch a list

`keys.jsonl`:

```jsonl
{"kind":"gemini","key":"AIza...","label":"buyer-a"}
{"kind":"openai","key":"sk-...","label":"buyer-b"}
{"kind":"relay","key":"sk-...","base":"https://gw.example.com/v1","label":"supplier-c"}
```

```bash
capcheck batch keys.jsonl         # → keys.jsonl.result.jsonl, exit 2 if any dead
capcheck report keys.jsonl.result.jsonl
```

```
total 3 | alive 2 (67%)
latency p50 412ms | max 1103ms
  gemini     alive 1 / dead 1
  openai     alive 1 / dead 0
```

## 5. Read the fields

| Field | Meaning |
|---|---|
| `alive` | the provider accepted the credential on a real request |
| `latency_ms` | end-to-end time of that one request |
| `model_count` / `models` | what the credential can actually reach |
| `checked_at` | UTC timestamp — a verdict is only valid for that moment |

## What this does not do

No credential storage, no proxy, no resale. Keys go in on the command line or from a file and are never written to disk.
