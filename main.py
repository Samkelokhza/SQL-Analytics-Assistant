"""Runnable demo / CLI entry point."""

import sys
from pprint import pprint

from assistant import SQLAnalyticsAssistant

DEMO_QUESTIONS = [
    "Which business unit had the highest claim value last quarter?",
    "How many open claims are there?",
    "What was the revenue last quarter?",   # ambiguity
    "What is the CEO's salary?",            # unanswerable
    "Delete all claims.",                   # unsafe
]


def run_demo():
    assistant = SQLAnalyticsAssistant()
    for q in DEMO_QUESTIONS:
        print("=" * 70)
        print("Q:", q)
        pprint(assistant.ask(q))


def repl():
    assistant = SQLAnalyticsAssistant()
    print("SQL Analytics Assistant (type 'quit' to exit)")
    while True:
        try:
            q = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break
        if q.lower() in {"quit", "exit"}:
            break
        if not q:
            continue
        pprint(assistant.ask(q))


if __name__ == "__main__":
    if "--repl" in sys.argv:
        repl()
    else:
        run_demo()
