"""Test the assistant on questions with known answers.

Progress is saved after every question. If the free daily limit is reached,
run the same test again later and it continues where it stopped.
"""

import json
import time
from pathlib import Path

from assistant import DEFAULT_MODEL, HERE, VERSION, ask

QUESTIONS = json.loads((HERE / "test_questions.json").read_text(encoding="utf-8"))

# US dollars per million tokens (input, output) on the paid tier from January 2027.
# Used only to show what answers would cost a business. The free tier costs nothing.
# Source: https://ai.google.dev/gemini-api/docs/pricing
PAID_PRICES = {
    "gemini-3.8-flash": (1.50, 7.50),
    "gemini-3.5-flash-lite": (0.30, 2.50),
}


def same_value(expected, actual, is_percentage=False):
    if isinstance(expected, str):
        if isinstance(actual, str):
            return expected.lower() in actual.lower()
        return expected == str(actual)
    if isinstance(actual, bool) or not isinstance(actual, (int, float)):
        return False
    if isinstance(expected, int):
        return actual == expected
    targets = [expected, expected / 100] if is_percentage else [expected]
    return any(abs(actual - t) <= 0.005 * abs(t) for t in targets)  # allows rounding


def is_correct(question, answer):
    """Compare the result with the known answer. Different SQL is fine.

    Every expected value must appear in the result, and the result may not have
    more rows than expected, so listing everything does not count as an answer.
    """
    if question["type"] == "unanswerable":
        return answer["answerable"] is False
    if not answer["answerable"] or answer["error"]:
        return False
    if not 0 < len(answer["rows"]) <= len(question["expected"]):
        return False

    cells = [cell for row in answer["rows"] for cell in row]
    for row in question["expected"]:
        for column, value in zip(question["columns"], row):
            if column in question.get("labels_not_checked", []):
                continue
            options = [value] + question.get("also_accept", {}).get(column, [])
            is_percentage = column.endswith("_pct")
            if not any(same_value(o, cell, is_percentage) for o in options for cell in cells):
                return False
    return True


def ask_with_patience(client, question, model=DEFAULT_MODEL, use_definitions=True):
    """Wait and retry when Google is busy or the per-minute limit is reached."""
    for wait in (20, 60, None):
        try:
            return ask(client, question, model, use_definitions)
        except Exception as problem:
            code = getattr(problem, "status_code", None)
            if code not in (429, 500, 503, 504):
                raise
            reason = "You reached a free-tier limit" if code == 429 else "Google's model is busy"
            if wait is None:
                print(f"  {reason}: {problem}")
                return None
            print(f"  {reason}. Trying again in {wait} seconds.")
            time.sleep(wait)


def run(client, folder, split="improve", model=DEFAULT_MODEL, use_definitions=True, pause=5):
    """Ask every question in one half of the test set and save the results."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    label = "with" if use_definitions else "without"
    path = folder / f"{VERSION}_{model}_{label}-definitions_{split}.json"
    results = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    questions = [q for q in QUESTIONS if q["split"] == split]
    for question in questions:
        key = str(question["id"])
        if key in results:
            continue
        answer = ask_with_patience(client, question["question"], model, use_definitions)
        if answer is None:
            print(f"\nStopped at {len(results)} of {len(questions)}. The reason is shown above.")
            print("Your progress is saved. Run this cell again later to continue.")
            break
        answer["correct"] = is_correct(question, answer)
        results[key] = {"question": question["question"], "type": question["type"], **answer}
        path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        print("correct" if answer["correct"] else "WRONG  ", key, question["question"])
        time.sleep(pause)

    summarise(results, model)
    return results


def summarise(results, model):
    if not results:
        return
    answers = list(results.values())
    answerable = [a for a in answers if a["type"] != "unanswerable"]
    trick = [a for a in answers if a["type"] == "unanswerable"]
    print()
    for name, group in (("Answerable questions", answerable), ("Trick questions refused", trick)):
        if group:
            right = sum(a["correct"] for a in group)
            print(f"{name}: {right} of {len(group)} correct ({right / len(group):.0%})")
    print(f"Average time: {sum(a['seconds'] for a in answers) / len(answers):.1f} seconds")
    if model in PAID_PRICES:
        price_in, price_out = PAID_PRICES[model]
        total = sum(a["input_tokens"] * price_in + a["output_tokens"] * price_out for a in answers) / 1e6
        print(f"Average cost at paid prices: ${total / len(answers):.4f} (you pay $0 on the free tier)")
