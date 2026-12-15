import re

SECTIONS = ["Incident title", "Incident severity", "Summary", "Probable root cause",
            "Supporting evidence", "Timeline of events", "Immediate resolution steps",
            "Long-term prevention recommendations", "Additional information needed"]

def parse_response(text):
    found, key = {}, None
    for line in text.splitlines():
        head = re.sub(r"^[\s#*\d.)]+|[\s*:]+$", "", line).lower()
        match = next((s for s in SECTIONS if s.lower() == head), None)
        if match:
            key, found[match] = match, []
        elif key:
            found[key].append(line)
    report = {s: "\n".join(found.get(s, [])).strip() or "Not provided in the AI response." for s in SECTIONS}
    if not found:
        report["Summary"] = text
    return report

def build_markdown(item):
    r = item["report"]
    out = [f"# Incident report: {r['Incident title']}", "", f"Source log: {item['name']}",
           "Status: root cause is PROBABLE, not confirmed. Verify before acting.", ""]
    for s in SECTIONS[1:]:
        out += [f"## {s}", r[s], ""]
    return "\n".join(out)
