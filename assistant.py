"""Main orchestrator: NL -> SQL -> validate -> execute -> explain."""

from db import create_db
from llm import call_llm, parse_llm_response
from schema import SYSTEM_PROMPT
from validator import validate_sql


class SQLAnalyticsAssistant:
    def __init__(self, conn=None):
        self.conn = conn or create_db()

    def ask(self, question: str) -> dict:
        raw = call_llm(SYSTEM_PROMPT, question)
        parsed = parse_llm_response(raw)

        if parsed["type"] == "ambiguity":
            return {
                "status": "needs_clarification",
                "question": parsed["message"],
                "sql": None,
                "rows": None,
                "explanation": parsed["message"],
            }

        if parsed["type"] == "unanswerable":
            return {
                "status": "unanswerable",
                "question": None,
                "sql": None,
                "rows": None,
                "explanation": parsed["message"],
            }

        sql = parsed["sql"]
        ok, result = validate_sql(sql)
        if not ok:
            return {
                "status": "rejected",
                "question": None,
                "sql": sql,
                "rows": None,
                "explanation": f"Query rejected by safety validator: {result}",
            }
        safe_sql = result

        try:
            cur = self.conn.execute(safe_sql)
            rows = [dict(r) for r in cur.fetchall()]
            columns = [d[0] for d in cur.description] if cur.description else []
        except Exception as e:
            return {
                "status": "error",
                "question": None,
                "sql": safe_sql,
                "rows": None,
                "explanation": f"SQL execution failed: {e}",
            }

        explanation = self._explain(question, safe_sql, columns, rows)
        return {
            "status": "ok",
            "question": None,
            "sql": safe_sql,
            "rows": rows,
            "columns": columns,
            "explanation": explanation,
        }

    def _explain(self, question, sql, columns, rows) -> str:
        if not rows:
            return f"No results found. I ran:\n{sql}"
        preview = rows[:5]
        return (
            f'You asked: "{question}"\n'
            f"I ran this query:\n  {sql}\n\n"
            f"Result ({len(rows)} row{'s' if len(rows) != 1 else ''}):\n"
            f"  Columns: {', '.join(columns)}\n"
            f"  Sample: {preview}\n\n"
            f"In plain English: {self._plain_english(columns, rows)}"
        )

    def _plain_english(self, columns, rows) -> str:
        if len(rows) == 1 and len(columns) == 1:
            return f"The answer is {rows[0][columns[0]]}."
        if len(rows) == 1:
            return "Single result row: " + ", ".join(
                f"{c}={rows[0][c]}" for c in columns
            )
        return "Top result: " + ", ".join(
            f"{c}={rows[0][c]}" for c in columns
        )
