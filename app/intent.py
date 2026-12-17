"""Intent step: turn a user's question into a structured QueryIntent.

The LLM may only use ids that exist in knowledge/metric_catalog.json.
Run a test from the project root, for example:
    python -m app.intent "Which market had the highest failure rate in 2024?"
"""

import json
import sys
from pathlib import Path

from app.llm import ask_llm

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = PROJECT_ROOT / "knowledge" / "metric_catalog.json"

INTENT_INSTRUCTIONS = """You turn a user's question about securities trade settlement data into a JSON object called QueryIntent.

Rules:
1. Use ONLY metric ids and dimension ids from the lists below. Never invent ids.
2. Return ONLY the JSON object. No explanation and no code fences.
3. Put any year, quarter, month range or relative date wording (for example "2024", "last quarter", or "2024 compared with 2023") in time_phrase, exactly as the user wrote it. Do NOT turn dates into filters. Comparisons between years or periods (such as "biggest increase" or "compared with") ARE supported—extract the metric, grouping dimension, and time_phrase, and do NOT mark them unsupported or ambiguous.
4. "month by month" means the dimension trade_month. "by year" means the dimension trade_year.
5. filters are for categorical conditions only. Each filter is {"column": <dimension id or flag column>, "operator": "=" or "in", "value": <value or list of values>}. Yes/No flag columns use "Yes" or "No". Use the exact allowed values.
6. ranking is for words like highest, lowest or top N: {"order": "desc" or "asc", "limit": <number>}. Otherwise it is null.
7. If the question is about something that is not in this dataset, set unsupported to a short reason and leave metric_ids empty.
8. If the metric or the grouping is unclear, add ONE short clarifying question to ambiguities. Do not guess.
9. Follow the AMBIGUOUS TERMS rules below.

JSON shape:
{
  "metric_ids": [],
  "dimensions": [],
  "filters": [],
  "time_phrase": null,
  "ranking": null,
  "ambiguities": [],
  "unsupported": null
}
"""


def load_catalog():
    """Read the metric catalog from disk."""
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def _catalog_digest(catalog):
    """Turn the catalog into a compact text list for the prompt."""
    lines = ["METRICS (use these ids):"]
    for m in catalog["metrics"]:
        synonyms = ", ".join(m["synonyms"])
        lines.append(f'- {m["id"]}: {m["description"]} (also called: {synonyms})')

    lines.append("")
    lines.append("DIMENSIONS (use these ids for groupings and filters):")
    for d in catalog["dimensions"]:
        allowed = d["allowed_values"]
        if isinstance(allowed, list):
            allowed_text = "; ".join(str(v) for v in allowed)
        else:
            allowed_text = str(allowed)
        lines.append(f'- {d["id"]}: {d["name"]}. Allowed values: {allowed_text}')

    flags = catalog["yes_no_flags"]
    lines.append("")
    lines.append("YES/NO FLAG COLUMNS (values are Yes or No): " + ", ".join(flags["columns"]))

    lines.append("")
    lines.append("AMBIGUOUS TERMS:")
    for a in catalog["ambiguous_terms"]:
        lines.append(f'- "{a["term"]}": {a["meaning"]} Rule: {a["default"]}')

    unsupported = catalog["unsupported_topics"]
    lines.append("")
    lines.append("NOT IN THIS DATASET: " + ", ".join(unsupported["examples"]))
    return "\n".join(lines)


def build_intent_prompt(question, catalog):
    """Put the rules, the catalog list and the question into one prompt."""
    return (
        INTENT_INSTRUCTIONS
        + "\n"
        + _catalog_digest(catalog)
        + "\n\nQUESTION: "
        + question
        + "\n\nJSON:"
    )


def _parse_json(text):
    """Pull the JSON object out of the LLM reply."""
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in the reply")
    return json.loads(text[start : end + 1])


def _check_ids(intent, catalog):
    """List every id in the intent that does not exist in the catalog."""
    metric_ids = {m["id"] for m in catalog["metrics"]}
    dimension_ids = {d["id"] for d in catalog["dimensions"]}
    flag_columns = set(catalog["yes_no_flags"]["columns"])
    problems = []

    for metric_id in intent.get("metric_ids") or []:
        if metric_id not in metric_ids:
            problems.append(f"Unknown metric id: {metric_id}")

    for dimension_id in intent.get("dimensions") or []:
        if dimension_id not in dimension_ids and dimension_id not in flag_columns:
            problems.append(f"Unknown dimension id: {dimension_id}")

    for f in intent.get("filters") or []:
        column = f.get("column")
        if column not in dimension_ids and column not in flag_columns:
            problems.append(f"Unknown filter column: {column}")

    return problems


def extract_intent(question):
    """Return the QueryIntent for a question, plus a list of problems found."""
    catalog = load_catalog()
    reply = ask_llm(build_intent_prompt(question, catalog))
    try:
        intent = _parse_json(reply)
    except Exception as error:
        return {
            "error": f"Could not read the LLM reply as JSON: {error}",
            "raw_reply": reply,
        }
    intent["problems"] = _check_ids(intent, catalog)
    return intent


if __name__ == "__main__":
    default_question = "Which settlement market had the highest failure rate in 2024?"
    question = " ".join(sys.argv[1:]) or default_question
    print("Question:", question)
    result = extract_intent(question)
    print(json.dumps(result, indent=2, ensure_ascii=False))