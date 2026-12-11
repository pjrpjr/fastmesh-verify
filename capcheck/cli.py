"""Command line: capcheck key|batch|report."""
import argparse, json, sys, time
from . import providers

VERDICT = {
    "alive": "ALIVE",
    "dead": "DEAD",
    "degraded": "DEGRADED",
}

def check_one(kind, key, base=None, model=None):
    if kind == "openai":
        return providers.probe_openai(base or "https://api.openai.com/v1", key, model or "gpt-4o-mini")
    if kind == "gemini":
        return providers.probe_gemini(key, model or "gemini-2.5-flash")
    if kind == "anthropic":
        return providers.probe_anthropic(key, model or "claude-3-5-haiku-20241022")
    if kind == "relay":
        if not base:
            raise SystemExit("relay 需要 --base https://gw.example.com/v1")
        return providers.probe_transit(base, key)
    raise SystemExit(f"unknown kind {kind}")

def main(argv=None):
    p = argparse.ArgumentParser(prog="capcheck", description="Verify AI capacity before you pay for it.")
    sub = p.add_subparsers(dest="cmd", required=True)

    k = sub.add_parser("key", help="check one key")
    k.add_argument("--kind", required=True, choices=["openai", "gemini", "anthropic", "relay"])
    k.add_argument("--key", required=True)
    k.add_argument("--base", default=None)
    k.add_argument("--model", default=None)
    k.add_argument("--json", action="store_true")

    b = sub.add_parser("batch", help="check many keys from a jsonl file")
    b.add_argument("file")
    b.add_argument("--out", default=None)

    r = sub.add_parser("report", help="summarize a batch result")
    r.add_argument("file")

    a = p.parse_args(argv)

    if a.cmd == "key":
        res = check_one(a.kind, a.key, a.base, a.model)
        res["checked_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            v = VERDICT["alive"] if res["alive"] else VERDICT["dead"]
            print(f"[{v}] {res['provider']} status={res['status']} {res['latency_ms']}ms models={res['model_count']}")
            if res.get("error"):
                print(f"       error: {res['error']}")
        return 0 if res["alive"] else 2

    if a.cmd == "batch":
        rows = []
        for line in open(a.file, encoding="utf-8"):
            line = line.strip()
            if not line: continue
            spec = json.loads(line)
            res = check_one(spec["kind"], spec["key"], spec.get("base"), spec.get("model"))
            res["label"] = spec.get("label", "")
            res["checked_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            rows.append(res)
        out = a.out or a.file + ".result.jsonl"
        with open(out, "w", encoding="utf-8") as f:
            for r_ in rows:
                f.write(json.dumps(r_, ensure_ascii=False) + "\n")
        alive = sum(1 for r_ in rows if r_["alive"])
        print(f"checked {len(rows)}: alive {alive} / dead {len(rows)-alive} → {out}")
        return 0 if alive == len(rows) else 2

    if a.cmd == "report":
        rows = [json.loads(l) for l in open(a.file, encoding="utf-8") if l.strip()]
        alive = [r_ for r_ in rows if r_["alive"]]
        lat = sorted(r_["latency_ms"] for r_ in alive) or [0]
        p50 = lat[len(lat)//2]
        print(f"total {len(rows)} | alive {len(alive)} ({len(alive)/max(1,len(rows)):.0%})")
        print(f"latency p50 {p50}ms | max {max(lat)}ms")
        by = {}
        for r_ in rows:
            by.setdefault(r_["provider"], [0, 0])[0 if r_["alive"] else 1] += 1
        for k_, (a_, d_) in sorted(by.items()):
            print(f"  {k_:<10} alive {a_} / dead {d_}")
        return 0
    return 1

if __name__ == "__main__":
    sys.exit(main())
