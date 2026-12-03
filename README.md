# Text-to-SQL with Clarification

Ask questions about a database in plain English; the system generates and runs the SQL.
Later versions detect **ambiguous questions** (e.g. "best customer") and ask a follow-up
before generating a query.

## What I built
- v1: English question -> SQL (LLM) -> executed on SQLite -> result
- Output validated with Pydantic, failed queries retried with the error message
- (v2, planned) clarification step for ambiguous questions

## Architecture
_Add a simple diagram here (draw.io / Excalidraw):_
`User question -> Prompt (schema + question) -> LLM -> Pydantic validation -> SQLite -> Result`

## Results
| Version | Questions | Correct | Accuracy |
|---|---|---|---|
| v1 (no clarification) | 50 | _ | _% |
| v2 (with clarification) | 50 | _ | _% |

_Fill these with real numbers from your test set (test_questions.csv)._

## Failures I found
- _Example: "last month" was interpreted as the last 30 days instead of the previous calendar month_
- _Add every wrong query and why it was wrong_

## Decisions
See `DECISIONS.md` (why SQLite, why this model, why SELECT-only, etc.)

## Run it
```
pip install -r requirements.txt
python setup_db.py
python app.py
```
