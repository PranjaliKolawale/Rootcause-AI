import re

LEVEL = re.compile(r"\b(CRITICAL|FATAL|ERROR|WARNING|WARN|INFO)\b")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?(?:Z|[+-]\d{2}:?\d{2})?")

def parse_log(text):
    entries = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        level = LEVEL.search(line[:80])
        if not level:
            if entries:  # stack trace or continuation line
                entries[-1]["details"].append(line.strip()[:300])
            continue
        stamp = STAMP.search(line[:80])
        name = level.group(1)
        entries.append({"line": number, "time": stamp.group(0) if stamp else "",
                        "level": "WARNING" if name == "WARN" else name,
                        "message": line[level.end():].strip(" ]:-|")[:500], "details": []})
    return entries
