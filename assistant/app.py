"""Web page for the Maven Market data assistant.

Run it on your own computer:  streamlit run assistant/app.py
"""

import json
from datetime import date

import pandas as pd
import streamlit as st
from google import genai

import build_database
from assistant import DATABASE, DEFINITIONS, HERE, ask, run_query

QUESTIONS_PER_VISITOR = 10
QUESTIONS_PER_DAY = 200  # the free tier allows 500 requests a day, and a question can use two

EXAMPLES = [30, 15, 27, 45]  # numbers from test_questions.json


@st.cache_resource(show_spinner="Preparing the data...")
def prepare():
    """Build the database once, and keep a count of today's questions for all visitors."""
    if not DATABASE.exists():
        build_database.main()
    return {"day": None, "asked": 0}


@st.cache_data
def load_examples():
    questions = json.loads((HERE / "test_questions.json").read_text(encoding="utf-8"))
    return [q for number in EXAMPLES for q in questions if q["id"] == number]


@st.cache_data(show_spinner=False, max_entries=500)
def get_answer(question):
    """Ask Gemini. Repeated questions come from the cache and use no quota."""
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    return ask(client, question)


def has_key():
    try:
        return "GEMINI_API_KEY" in st.secrets
    except FileNotFoundError:  # no secrets file on this computer
        return False


def quota_left(counter):
    today = date.today()
    if counter["day"] != today:
        counter.update(day=today, asked=0)
    return (
        counter["asked"] < QUESTIONS_PER_DAY
        and st.session_state.get("asked", 0) < QUESTIONS_PER_VISITOR
    )


def readable(name):
    """Turn a column name into a heading. Unnamed calculations become 'Result'."""
    return "Result" if "(" in name or "'" in name else name.replace("_pct", " (%)").replace("_", " ").capitalize()


def show_table(columns, rows):
    headings = []
    for column in columns:
        heading, copy = readable(column), 2
        while heading in headings:
            heading, copy = f"{readable(column)} {copy}", copy + 1
        headings.append(heading)
    table = pd.DataFrame(rows, columns=headings)
    decimals = {c: "{:,.2f}" for c in table.select_dtypes("float").columns}
    st.dataframe(table.style.format(decimals), hide_index=True, width="stretch")


def show_answer(answer):
    if answer["error"]:
        st.warning("I could not write a working query for that. Try asking it in a different way.")
    elif not answer["answerable"]:
        st.info(f"**The data can't answer this.** {answer['explanation']}")
        return
    else:
        st.write(answer["explanation"])
        show_table(answer["columns"], answer["rows"])
    if answer["sql"]:
        with st.expander("See the SQL behind this answer"):
            st.code(answer["sql"], language="sql", wrap_lines=True)


def show_example(example):
    """Examples use checked SQL, so they work even when Gemini is unavailable."""
    if example["type"] == "unanswerable":
        st.info(f"**The data can't answer this.** {example['reason']}")
        return
    show_table(*run_query(example["sql"]))
    with st.expander("See the SQL behind this answer"):
        st.code(example["sql"], language="sql", wrap_lines=True)


st.set_page_config(page_title="Ask Maven Market's data", page_icon="🛒")
counter = prepare()

st.title("Ask Maven Market's data")
st.write(
    "Ask about sales, profit, customers, products, stores or returns for a grocery chain "
    "with 24 stores in the USA, Mexico and Canada. The data covers 1997 and 1998."
)

with st.form("ask"):
    question = st.text_input(
        "Your question", max_chars=300,
        placeholder="Which five brands sold the most units in Mexico?",
    ).strip()
    submitted = st.form_submit_button("Ask", type="primary")

if submitted and question:
    if not has_key():
        st.error("The assistant is not connected yet. Please try the examples below.")
    elif not quota_left(counter):
        st.warning("The free question limit has been reached. Please try the examples below, or come back tomorrow.")
    else:
        counter["asked"] += 1
        st.session_state["asked"] = st.session_state.get("asked", 0) + 1
        try:
            with st.spinner("Writing and running a query. This can take up to 30 seconds..."):
                answer = get_answer(question)
        except Exception as problem:
            print("Gemini request failed:", type(problem).__name__, problem)  # visible only in the app's logs
            st.warning("The AI service is busy right now. Please try again in a minute, or see the examples below.")
        else:
            show_answer(answer)

st.subheader("Examples with checked answers")
for example in load_examples():
    with st.expander(example["question"]):
        show_example(example)

st.divider()
st.caption(
    "**How far can you trust it?** On 22 test questions it had not seen before, it got 17 of 18 answerable "
    "questions right and refused all 4 that the data can't answer. It can still make mistakes, so check the SQL. "
    "Numbers come from the database, not from the AI."
)
with st.expander("How the figures are defined"):
    st.markdown(DEFINITIONS.read_text(encoding="utf-8").replace("# Business definitions\n", "").replace("## ", "#### "))
st.caption(
    "Questions are sent to Google Gemini's free tier, so please don't enter personal information. "
    "Built by Yash Raut. [Code and test results](https://github.com/yashr2812/Retail-Business-Analytics)"
)
