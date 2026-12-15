# RootCause AI

**Turn a raw log file into a structured incident report.**

RootCause AI helps developers and DevOps engineers investigate application failures. It parses a log, shows what went wrong and when, and builds an evidence-based prompt for ChatGPT. No API key or paid service is needed.

## The problem

When an application fails, the answer is usually somewhere in the logs. Finding it means reading many lines by hand, spotting patterns and working out which event came first.

## The solution

1. Upload a `.log` or `.txt` file, or load a sample.
2. Review the counts, chart, timeline and repeated errors.
3. Copy the generated investigation prompt into ChatGPT.
4. Paste the reply back.
5. Download the incident report.

The AI step is **manual by design**: the app never calls an AI service. You see the full prompt before anything is shared.

## Features

- Detects INFO, WARN, WARNING, ERROR, CRITICAL and FATAL entries
- Dashboard with severity chart and incident timeline
- Groups repeated errors and flags database, memory, HTTP 5xx, timeout and disk patterns
- Prompt that asks for line-number evidence and marks logs as untrusted data
- Report download in Markdown or TXT, with the cause labelled as probable
- Three sample incidents

## Tech stack

Python, Flask, HTML, CSS, JavaScript, Bootstrap 5, Chart.js, Gunicorn and Docker.

## Architecture

```mermaid
flowchart LR
    U[User] -->|log file| F[Flask app]
    F --> P[Log parser]
    P --> D[Incident detector]
    D --> B[Dashboard]
    D --> G[Prompt generator]
    G -.->|copy| C[ChatGPT]
    C -.->|paste reply| R[Report generator]
    R --> O[Markdown or TXT]
```

## Project structure

```
rootcause-ai/
├── app.py                  # routes, upload checks, in-memory storage
├── analyzer/
│   ├── log_parser.py       # lines to structured entries
│   ├── incident_detector.py
│   ├── prompt_generator.py
│   └── report_generator.py
├── templates/              # HTML pages
├── static/                 # CSS and chart script
├── sample_logs/
├── test_app.py             # integration tests
├── requirements.txt
└── Dockerfile
```

## Run locally

You need Python 3 with `venv`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000.

On Ubuntu, if creating the virtual environment fails, run `sudo apt install python3-full`, delete `.venv` and try again.

Run the tests with:

```bash
python test_app.py
```

## Run with Docker (optional)

```bash
docker build -t rootcause-ai .
docker run --rm -p 5000:5000 rootcause-ai
```

Then open http://localhost:5000.

## Sample incidents

| Sample | Entries | Errors | Warnings | Critical/Fatal | Error rate |
|---|---|---|---|---|---|
| Database connection failure | 7 | 3 | 2 | 1 | 57.1% |
| High memory usage | 7 | 1 | 3 | 2 | 42.9% |
| API returning HTTP 500 | 7 | 4 | 1 | 0 | 57.1% |

Error rate is errors plus critical and fatal events, divided by all entries.

## Security notes

- Uploads are limited to 1 MB, checked, and never executed or saved to disk
- Displayed content is escaped
- Logs may contain secrets or personal data, so **check the prompt before pasting it into ChatGPT**
- Marking logs as untrusted reduces prompt injection risk but cannot remove it
- This is a hackathon MVP with no login, so do not expose it to the internet

## Limitations

- Analyses are held in memory and lost on restart
- Log levels must be uppercase and near the start of the line
- The prompt includes at most the first 150 selected entries
- Pattern detection is keyword-based and can give false matches
- Bootstrap, Chart.js and fonts need an internet connection

## Future improvements

- Redact secrets before showing the prompt
- Check the line numbers cited by the AI against the log
- Support JSON and other log formats
- Save incident history
- Optional local AI model
