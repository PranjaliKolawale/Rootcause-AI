import re
from collections import Counter

PATTERNS = {"Database connectivity": r"database|\bdb\b|postgres|mysql|connection pool",
            "Memory pressure": r"memory|heap|\boom\b|garbage collect",
            "HTTP 5xx responses": r"\b(500|502|503|504)\b",
            "Timeouts": r"timeout|timed out", "Disk or storage": r"disk|no space left"}

def analyze(entries):
    counts = Counter(e["level"] for e in entries)
    problems = [e for e in entries if e["level"] != "INFO"]
    total, errors = len(entries), counts["ERROR"]
    critical = counts["CRITICAL"] + counts["FATAL"]
    shapes = Counter(re.sub(r"0x[0-9a-f]+|\d+", "N", e["message"]) for e in problems)
    signals = [{"name": n, "hits": sum(bool(re.search(rx, e["message"], re.I)) for e in problems)}
               for n, rx in PATTERNS.items()]
    return {"total": total, "errors": errors, "warnings": counts["WARNING"], "critical": critical,
            "error_pct": round(100 * (errors + critical) / total, 1),
            "distribution": {k: counts[k] for k in ("INFO", "WARNING", "ERROR", "CRITICAL", "FATAL")},
            "timeline": problems[:100],
            "recent": [e for e in problems if e["level"] != "WARNING"][-8:][::-1],
            "repeated": [{"message": m, "count": c} for m, c in shapes.most_common(8) if c > 1],
            "signals": sorted((s for s in signals if s["hits"]), key=lambda s: -s["hits"])}
