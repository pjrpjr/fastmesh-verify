# capcheck

**Verify AI capacity before you pay for it.**

A dead API key, a rate-limited relay, or a silent downgrade costs more than the key
itself — it costs the job that was running on it. `capcheck` answers three questions
in one call:

- is this credential **alive**?
- how much **latency** does it add?
- which **models** does it actually serve?

## Install

```bash
pip install git+https://github.com/pjrpjr/fastmesh-verify@v0.1.0
# PyPI package pending; use the GitHub install for now
# from source:
git clone https://github.com/pjrpjr/fastmesh-verify && cd fastmesh-verify && pip install -e .
```

Zero runtime dependencies. Python 3.9+.

## Use

```bash
# one key
capcheck key --kind openai    --key sk-... 
capcheck key --kind gemini    --key AIza...
capcheck key --kind anthropic --key sk-ant-...
capcheck key --kind relay     --key sk-... --base https://gw.example.com/v1

# machine readable
capcheck key --kind gemini --key AIza... --json

# a batch (jsonl: {"kind","key","base?","model?","label?"})
capcheck batch keys.jsonl
capcheck report keys.jsonl.result.jsonl
```

Exit codes: `0` all alive, `2` something dead — safe to gate a pipeline on it.

Sample output:

```
[ALIVE] openai status=200 412ms models=52
[DEAD]  gemini status=400 1009ms models=0
        error: API key not valid. Please pass a valid API key.
```

## Why it exists

The AI-credit market runs on resold capacity: relay keys, trial projects, enterprise
quotas. The buyer's risk is not price — it is **capacity that stops working mid-run**.
Teams doing long coding or distillation jobs lose the whole job when a key dies at
hour three.

`capcheck` turns "trust me, it works" into a timestamped, machine-readable verdict that
can be attached to a delivery, checked on a schedule, or used to arbitrate a refund.

## What it does not do

No credential storage, no proxy, no resale. It reads the provider's own public surface
and reports what it sees. Keys are passed on the command line or from a file and never
written to disk.

## License

MIT
