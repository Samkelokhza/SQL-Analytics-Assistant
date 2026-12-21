"""SQL safety validation layer."""

import re

import sqlparse

FORBIDDEN_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
    "TRUNCATE", "REPLACE", "ATTACH", "DETACH", "PRAGMA", "VACUUM",
}


def validate_sql(sql: str, max_limit: int = 100) -> tuple[bool, str]:
    """
    Returns (is_valid, reason_or_normalized_sql).
    Enforces: single SELECT statement, no forbidden keywords, LIMIT present.
    """
    if not sql or not sql.strip():
        return False, "Empty SQL."

    statements = [s for s in sqlparse.parse(sql) if str(s).strip()]
    if len(statements) != 1:
        return False, "Only a single SQL statement is allowed."

    stmt = statements[0]
    stmt_type = stmt.get_type()
    if stmt_type != "SELECT":
        return False, f"Only SELECT statements are allowed (got {stmt_type})."

    # Token-level keyword scan so column names like 'update_date' don't trip it
    tokens = [
        t.value.upper()
        for t in stmt.flatten()
        if t.ttype is not None and t.ttype in sqlparse.tokens.Keyword
    ]
    for kw in tokens:
        if kw in FORBIDDEN_KEYWORDS:
            return False, f"Forbidden keyword detected: {kw}"

    # Enforce LIMIT
    normalized = sql.rstrip(";").strip()
    if not re.search(r"\bLIMIT\b", normalized, flags=re.IGNORECASE):
        normalized += f" LIMIT {max_limit}"
    else:
        m = re.search(r"\bLIMIT\s+(\d+)", normalized, flags=re.IGNORECASE)
        if m and int(m.group(1)) > max_limit:
            normalized = re.sub(
                r"\bLIMIT\s+\d+", f"LIMIT {max_limit}",
                normalized, flags=re.IGNORECASE,
            )

    return True, normalized
