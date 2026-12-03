"""Text-to-SQL v1: English question -> SQL -> result.

Setup:
    pip install -r requirements.txt
    set GEMINI_API_KEY=your_key      (Windows)  /  export GEMINI_API_KEY=your_key  (Mac/Linux)
    python setup_db.py
    python app.py
"""
import json
import os
import sqlite3

from google import genai
from pydantic import BaseModel, ValidationError

MODEL = "gemini-3.5-flash-lite"   # change if this name is not available in your account
DB_PATH = "shop.db"
MAX_RETRIES = 2


class SQLAnswer(BaseModel):
    sql: str
    explanation: str


def get_schema(conn: sqlite3.Connection) -> str:
    rows = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL"
    ).fetchall()
    return "\n".join(r[0] for r in rows)


def call_llm(prompt: str) -> str:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return client.models.generate_content(model=MODEL, contents=prompt).text


def build_prompt(schema: str, question: str, error: str | None = None) -> str:
    p = f"""You are a SQLite expert. Given this schema:

{schema}

Write ONE read-only SELECT query that answers the question.
Reply with JSON only, no markdown, in this format:
{{"sql": "...", "explanation": "..."}}

Question: {question}
"""
    if error:
        p += f"\nYour previous query failed with: {error}\nFix it."
    return p


def clean_json(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.removeprefix("json").strip()
    return text


def ask(question: str, conn: sqlite3.Connection):
    schema = get_schema(conn)
    error = None
    for attempt in range(MAX_RETRIES + 1):
        raw = call_llm(build_prompt(schema, question, error))
        try:
            answer = SQLAnswer(**json.loads(clean_json(raw)))
        except (json.JSONDecodeError, ValidationError) as e:
            error = f"invalid JSON output: {e}"
            continue

        if not answer.sql.strip().lower().startswith("select"):
            error = "only SELECT queries are allowed"
            continue

        try:
            rows = conn.execute(answer.sql).fetchall()
            return answer, rows
        except sqlite3.Error as e:
            error = str(e)          # retry with the error message
    return None, error


if __name__ == "__main__":
    conn = sqlite3.connect(DB_PATH)
    print("Ask a question about the shop data (type 'quit' to exit)")
    while True:
        q = input("\n> ").strip()
        if q.lower() in {"quit", "exit"}:
            break
        answer, result = ask(q, conn)
        if answer is None:
            print("Failed:", result)
        else:
            print("SQL:", answer.sql)
            print("Why:", answer.explanation)
            for row in result[:10]:
                print(row)
