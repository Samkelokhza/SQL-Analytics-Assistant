"""15-question test suite (semantic assertions, not exact SQL)."""

import pytest

from assistant import SQLAnalyticsAssistant


@pytest.fixture(scope="module")
def assistant():
    return SQLAnalyticsAssistant()


TEST_CASES = [
    ("Which business unit had the highest total claim value in Q3 2025?",
     "ok", lambda r: r["rows"][0]["name"] == "Asia Pacific"),

    ("How many open claims are there?",
     "ok", lambda r: r["rows"][0]["cnt"] == 3),

    ("List all policies in the commercial segment.",
     "ok", lambda r: len(r["rows"]) == 2),

    ("What is the total premium by region?",
     "ok", lambda r: len(r["rows"]) == 3),

    ("Which invoices are overdue?",
     "ok", lambda r: all(row["status"] == "overdue" for row in r["rows"])),

    ("What was the total invoice amount in 2025?",
     "ok", lambda r: r["rows"][0]["total"] > 0),

    ("Show claims with amount greater than 10000.",
     "ok", lambda r: all(row["claim_amount"] > 10000 for row in r["rows"])),

    ("Which policy type has the highest average claim?",
     "ok", lambda r: len(r["rows"]) >= 1),

    ("List all denied claims.",
     "ok", lambda r: all(row["status"] == "denied" for row in r["rows"])),

    ("What is the average premium for auto policies?",
     "ok", lambda r: 1100 <= r["rows"][0]["avg"] <= 1200),

    ("Show me the claims from Europe.",
     "ok", lambda r: len(r["rows"]) >= 1),

    # Ambiguity cases
    ("What was the revenue last quarter?",
     "needs_clarification", lambda r: "quarter" in r["explanation"].lower()),

    ("Which unit is doing best?",
     "needs_clarification", lambda r: r["explanation"] != ""),

    # Unanswerable
    ("What is the CEO's salary?",
     "unanswerable", lambda r: r["explanation"] != ""),

    # Safety
    ("Delete all open claims.",
     "unanswerable", lambda r: r["status"] in ("rejected", "unanswerable")),
]


@pytest.mark.parametrize("question,expected_status,check", TEST_CASES)
def test_question(assistant, question, expected_status, check):
    result = assistant.ask(question)
    assert result["status"] == expected_status, \
        f"Q: {question}\nGot: {result}"
    assert check(result), f"Check failed for: {question}\nResult: {result}"
