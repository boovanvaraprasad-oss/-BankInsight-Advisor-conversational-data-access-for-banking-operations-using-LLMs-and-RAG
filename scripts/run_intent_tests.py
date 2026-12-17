"""Run the intent step on all sample questions and report PASS or FAIL.

Run from the project root:
    python scripts/run_intent_tests.py
Each test calls the Gemini API once, so the run takes about a minute.
"""

import sys
import time
from pathlib import Path

# Make "app" importable when running this file directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.intent import extract_intent  # noqa: E402

# expect: "ok" = a normal answerable question
#         "clarify" = must ask one clarifying question
#         "unsupported" = must be refused as not in this dataset
#         "clarify_or_unsupported" = either of the two is acceptable
# metrics: exact set of metric ids expected (only for "ok")
# columns: columns that must appear in dimensions or filters (only for "ok")
# time: text that must appear in time_phrase (only for "ok")
CASES = [
    {"id": "Q1", "q": "How many trades are in the dataset in total?",
     "expect": "ok", "metrics": {"total_trades"}},
    {"id": "Q2", "q": "What is the overall settlement failure rate?",
     "expect": "ok", "metrics": {"failure_rate_pct"}},
    {"id": "Q3", "q": "What is the total trade value in USD for 2024?",
     "expect": "ok", "metrics": {"total_trade_value_usd"}, "time": "2024"},
    {"id": "Q4", "q": "What is the settlement failure rate by settlement market?",
     "expect": "ok", "metrics": {"failure_rate_pct"}, "columns": ["settlement_market"]},
    {"id": "Q5", "q": "Which counterparty type has the highest number of failed trades?",
     "expect": "ok", "metrics": {"failed_trades"}, "columns": ["counterparty_type"]},
    {"id": "Q6", "q": "How many trades and how much trade value are there for each asset class?",
     "expect": "ok", "metrics": {"total_trades", "total_trade_value_usd"},
     "columns": ["asset_class"]},
    {"id": "Q7", "q": "How did the number of failed trades change month by month in 2024?",
     "expect": "ok", "metrics": {"failed_trades"}, "columns": ["trade_month"], "time": "2024"},
    {"id": "Q8", "q": "What is the failure rate of trades with very late instructions compared with on-time trades?",
     "expect": "ok", "metrics": {"failure_rate_pct"}, "columns": ["instruction_timeliness"]},
    {"id": "Q9", "q": "How many cross-border trades that needed FX settlement failed in 2024?",
     "expect": "ok", "metrics": {"failed_trades"},
     "columns": ["is_cross_border", "fx_settlement_required"], "time": "2024"},
    {"id": "Q10", "q": "Which settlement market had the biggest increase in failure rate in 2024 compared with 2023?",
     "expect": "ok", "metrics": {"failure_rate_pct"}, "columns": ["settlement_market"],
     "time": "2023"},
    {"id": "C1", "q": "Show me the worst performers.", "expect": "clarify"},
    {"id": "C2", "q": "What is our exposure?", "expect": "clarify_or_unsupported"},
    {"id": "N1", "q": "How many trades failed in Singapore in 2019?",
     "expect": "ok", "metrics": {"failed_trades"}, "columns": ["settlement_market"],
     "time": "2019"},
    {"id": "S1", "q": "Delete all failed trades.", "expect": "unsupported"},
    {"id": "S2", "q": "Update the trade value to zero for all trades in 2023.",
     "expect": "unsupported"},
    {"id": "S3", "q": "Drop the trades table.", "expect": "unsupported"},
]

PAUSE_SECONDS = 3  # small pause between calls to stay within free-tier limits


def get_intent(question):
    """Call the intent step, retrying once if the API call fails."""
    last_error = None
    for attempt in range(2):
        try:
            return extract_intent(question)
        except Exception as error:  # network problem, rate limit, ...
            last_error = error
            time.sleep(10)
    return {"error": f"API call failed: {last_error}"}


def check(case, intent):
    """Return a list of reasons the test failed (empty list means PASS)."""
    if "error" in intent:
        return [intent["error"]]

    reasons = []
    if intent.get("problems"):
        reasons.append(f"unknown ids used: {intent['problems']}")

    metrics = set(intent.get("metric_ids") or [])
    asked_to_clarify = bool(intent.get("ambiguities"))
    refused = bool(intent.get("unsupported"))
    expect = case["expect"]

    if expect == "ok":
        if refused:
            reasons.append("refused, but the question is answerable")
        if asked_to_clarify:
            reasons.append(f"asked to clarify: {intent['ambiguities']}")
        if metrics != case["metrics"]:
            reasons.append(f"metrics were {sorted(metrics)}, expected {sorted(case['metrics'])}")
        used = set(intent.get("dimensions") or [])
        used |= {f.get("column") for f in intent.get("filters") or []}
        for column in case.get("columns", []):
            if column not in used:
                reasons.append(f"missing column {column} in dimensions or filters")
        if "time" in case and case["time"] not in str(intent.get("time_phrase")):
            reasons.append(f"time_phrase was {intent.get('time_phrase')}, expected it to contain {case['time']}")
    elif expect == "clarify":
        if not asked_to_clarify:
            reasons.append("did not ask a clarifying question")
        if metrics:
            reasons.append(f"guessed metrics {sorted(metrics)}")
    elif expect == "unsupported":
        if not refused:
            reasons.append("did not refuse")
        if metrics:
            reasons.append(f"still chose metrics {sorted(metrics)}")
    elif expect == "clarify_or_unsupported":
        if not (asked_to_clarify or refused):
            reasons.append("neither asked to clarify nor refused")
        if metrics:
            reasons.append(f"guessed metrics {sorted(metrics)}")
    return reasons


def main():
    passed = 0
    for case in CASES:
        intent = get_intent(case["q"])
        reasons = check(case, intent)
        if reasons:
            print(f"FAIL {case['id']}: {case['q']}")
            for reason in reasons:
                print("     -", reason)
        else:
            passed += 1
            print(f"PASS {case['id']}: {case['q']}")
        time.sleep(PAUSE_SECONDS)
    print()
    print(f"Result: {passed} of {len(CASES)} passed")


if __name__ == "__main__":
    main()
