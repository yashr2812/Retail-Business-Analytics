"""Ask the Maven Market data a question in plain English.

1. Gemini gets the question, the table structure and the business definitions.
2. It returns one SQL query, or says the data cannot answer the question.
3. The query runs on a read-only copy of the data, with time and row limits.

Numbers always come from the database, never from the model.
"""

import json
import sqlite3
import time
from pathlib import Path

HERE = Path(__file__).parent
DATABASE = HERE / "maven_market.db"
DEFINITIONS = HERE / "business_definitions.md"

DEFAULT_MODEL = "gemini-3.5-flash-lite"

# Raise this when the prompt or logic changes, so test results are kept apart.
# v1: first version. v2: one more try when a query fails.
# v3: full table names instead of aliases, and a list of how tables join.
VERSION = "v3"

MAX_ROWS = 100
MAX_SECONDS = 10

INSTRUCTIONS = """You answer questions about Maven Market, a grocery chain, by writing SQLite queries.

Rules:
- Use only the tables and columns listed below.
- Write full table names, such as products.product_retail_price. Do not use short aliases such as T1 or T2.
- Before using a column, check in the list which table it belongs to.
- Write one SELECT statement that returns just what was asked: the names and the numbers behind the answer.
- If the question asks for the highest, lowest or top few, return only those rows.
- Give percentages as numbers from 0 to 100.
- Dates are text in the form YYYY-MM-DD.
- If the data cannot answer the question, set answerable to false, leave sql empty and say what is missing. Never guess or use a substitute measure.
- In explanation, say in one or two plain sentences how the query answers the question, or why the data cannot. Do not state any numbers.
"""

TABLE_LINKS = """How the tables join:
- transactions.product_id = products.product_id
- transactions.customer_id = customers.customer_id
- transactions.store_id = stores.store_id
- returns.product_id = products.product_id
- returns.store_id = stores.store_id
- stores.region_id = regions.region_id
"""

ANSWER_FORMAT = {
    "type": "object",
    "properties": {
        "answerable": {"type": "boolean"},
        "sql": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["answerable", "sql", "explanation"],
}


def describe_tables():
    """List every table and column, with the possible values of short text columns."""
    connection = sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True)
    lines = []
    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    )
    for (table,) in tables.fetchall():
        lines.append(f"Table {table}")
        for _, column, kind, *_ in connection.execute(f"PRAGMA table_info({table})").fetchall():
            line = f"- {column} {kind}"
            if kind == "TEXT":
                values = connection.execute(
                    f"SELECT DISTINCT {column} FROM {table} WHERE {column} IS NOT NULL LIMIT 11"
                ).fetchall()
                if len(values) <= 10:
                    line += " (" + ", ".join(sorted(value for (value,) in values)) + ")"
            lines.append(line)
    connection.close()
    return "\n".join(lines)


def build_prompt(use_definitions=True):
    prompt = f"{INSTRUCTIONS}\n# Tables\n\n{describe_tables()}\n\n{TABLE_LINKS}"
    if use_definitions:
        prompt += "\n" + DEFINITIONS.read_text(encoding="utf-8")
    return prompt


def allow_reading_only(action, *_):
    """SQLite calls this for every step of a query. Anything but reading is refused."""
    allowed = {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_FUNCTION,
        sqlite3.SQLITE_RECURSIVE,
    }
    return sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY


def run_query(sql):
    """Run one SELECT and return (column names, rows)."""
    connection = sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True)
    try:
        connection.set_authorizer(allow_reading_only)
        deadline = time.monotonic() + MAX_SECONDS
        connection.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)
        cursor = connection.execute(sql)  # sqlite3 refuses more than one statement
        if cursor.description is None:
            raise sqlite3.Error("The query returned nothing to show.")
        columns = [column[0] for column in cursor.description]
        return columns, cursor.fetchmany(MAX_ROWS)
    finally:
        connection.close()


def ask(client, question, model=DEFAULT_MODEL, use_definitions=True):
    """Answer one question. If the query fails, the model sees the error and gets one more try."""
    started = time.monotonic()
    prompt = build_prompt(use_definitions)
    answer = ask_once(client, prompt, question, model)
    if answer["error"]:
        retry = ask_once(client, prompt, (
            f"{question}\n\nYour previous query failed.\n"
            f"Query: {answer['sql']}\nError: {answer['error']}\n"
            "Check it against the table list and write a corrected query."
        ), model)
        retry["first_error"] = answer["error"]
        retry["input_tokens"] += answer["input_tokens"]
        retry["output_tokens"] += answer["output_tokens"]
        answer = retry
    answer["seconds"] = round(time.monotonic() - started, 1)
    return answer


def ask_once(client, prompt, question, model):
    """Get one query from the model and run it. Problems are returned in 'error'."""
    interaction = client.interactions.create(
        model=model,
        system_instruction=prompt,
        input=question,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": ANSWER_FORMAT,
        },
        store=False,  # do not keep the conversation on Google's side for later use
    )
    usage = interaction.usage
    answer = {
        "answerable": None, "sql": "", "explanation": "",
        "columns": [], "rows": [], "error": None,
        "input_tokens": (usage and usage.total_input_tokens) or 0,
        "output_tokens": usage and (usage.total_output_tokens or 0) + (usage.total_thought_tokens or 0) or 0,
    }
    try:
        answer.update(json.loads(interaction.output_text or ""))
        if answer["answerable"]:
            answer["columns"], rows = run_query(answer["sql"])
            answer["rows"] = [list(row) for row in rows]
    except (ValueError, TypeError, KeyError, sqlite3.Error, sqlite3.Warning) as problem:
        answer["error"] = str(problem)
    return answer


def show(answer):
    """Print an answer with the SQL behind it."""
    print(answer["explanation"])
    if answer["error"]:
        print("\nThe query did not work:", answer["error"])
    elif answer["answerable"]:
        print("\n" + " | ".join(answer["columns"]))
        for row in answer["rows"]:
            print(" | ".join(f"{v:,.2f}" if isinstance(v, float) else str(v) for v in row))
    if answer["sql"]:
        print("\nSQL used:\n" + answer["sql"])
