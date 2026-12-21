# SQL Analytics Assistant

A natural-language-to-SQL tool over a small finance/claims database.
Ask business questions in plain English; get back the generated SQL,
the result table, and a plain-English explanation — with safety
validation and explicit ambiguity handling.

## Features

- **Schema-aware prompting** — the LLM sees exact columns, types, and date context.
- **SQL validation layer** — blocks DML/DDL, enforces single SELECT, caps LIMIT at 100.
- **Read-only execution** — SQLite connection only ever runs SELECTs.
- **Ambiguity handler** — asks for clarification instead of guessing.
- **Transparent results** — every answer shows the exact SQL that was run.
- **Test suite** — 15 questions with semantic assertions.
