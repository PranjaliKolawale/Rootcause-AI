import os, secrets, uuid
from collections import OrderedDict
from flask import Flask, Response, abort, flash, redirect, render_template, request, session, url_for
from analyzer.log_parser import parse_log
from analyzer.incident_detector import analyze
from analyzer.prompt_generator import build_prompt
from analyzer.report_generator import parse_response, build_markdown

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
STORE = OrderedDict()  # in memory only; logs are never written to disk
SAMPLES = {"database": "database_error.log", "memory": "memory_warning.log", "api": "api_failure.log"}

def current():
    return STORE.get(session.get("rid"))

def ingest(name, raw):
    if not raw.strip():
        raise ValueError("The file is empty. Choose a log with at least one entry.")
    if b"\x00" in raw:
        raise ValueError("This looks like a binary or corrupted file.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("The file is not valid UTF-8 text.")
    entries = parse_log(text)
    if not entries:
        raise ValueError("No log levels (INFO, WARN, ERROR...) were found in this file.")
    rid = uuid.uuid4().hex
    result = analyze(entries)
    STORE[rid] = {"name": name, "a": result, "prompt": build_prompt(name, entries, result), "report": None}
    while len(STORE) > 50:
        STORE.popitem(last=False)
    session["rid"] = rid

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/upload")
def upload():
    f = request.files.get("log")
    try:
        if not f or not f.filename:
            raise ValueError("Choose a .log or .txt file first.")
        name = os.path.basename(f.filename.replace("\\", "/"))[:100]
        if not name.lower().endswith((".log", ".txt")):
            raise ValueError("Only .log and .txt files are supported.")
        ingest(name, f.read())
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("index"))
    return redirect(url_for("dashboard"))

@app.post("/sample/<key>")
def sample(key):
    if key not in SAMPLES:
        abort(404)
    with open(os.path.join(app.root_path, "sample_logs", SAMPLES[key]), "rb") as fh:
        ingest(SAMPLES[key], fh.read())
    return redirect(url_for("dashboard"))

def page(template, **kw):
    item = current()
    if not item:
        flash("Upload a log or load a sample to begin.")
        return redirect(url_for("index"))
    return render_template(template, item=item, a=item["a"], **kw)

@app.get("/dashboard")
def dashboard():
    return page("dashboard.html")

@app.get("/analysis")
def analysis():
    return page("analysis.html")

@app.route("/investigation", methods=["GET", "POST"])
def investigation():
    item = current()
    if request.method == "POST" and item:
        text = request.form.get("response", "").strip()
        if not text:
            flash("Paste ChatGPT's response before analyzing it.")
        else:
            item["report"] = parse_response(text[:50000])
            return redirect(url_for("reports"))
    return page("investigation.html")

@app.get("/reports")
def reports():
    return page("reports.html")

@app.get("/reports/download/<fmt>")
def download(fmt):
    item = current()
    if not item or not item["report"] or fmt not in ("md", "txt"):
        abort(404)
    body = build_markdown(item)
    if fmt == "txt":
        body = body.replace("## ", "").replace("# ", "")
    return Response(body, mimetype="text/plain",
                    headers={"Content-Disposition": f"attachment; filename=incident_report.{fmt}"})

@app.errorhandler(413)
def too_large(_):
    flash("The upload is larger than 1 MB. Trim the log and try again.")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(port=5000)
