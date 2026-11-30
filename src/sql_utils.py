"""Run SQL safely on a SQLite file and compare results."""
import sqlite3
import time
from collections import Counter


def run_sql(db_path, sql, timeout_s=5.0):
    """Run one query. Returns (rows, error). error is None when it worked."""
    try:
        # mode=ro opens the database read-only, so a bad query can't change it
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.Error as e:
        return None, f"open failed: {e}"
    start = time.monotonic()
    # Windows has no signal.alarm, so we stop slow queries this way instead:
    # SQLite calls this function every 10,000 steps; returning True cancels the query.
    conn.set_progress_handler(lambda: time.monotonic() - start > timeout_s, 10_000)
    conn.text_factory = lambda b: b.decode(errors="replace")
    try:
        rows = conn.execute(sql).fetchall()
        return rows, None
    except sqlite3.OperationalError as e:
        if "interrupted" in str(e):
            return None, "timeout"
        return None, str(e)
    except Exception as e:  # any other problem counts as an error
        return None, str(e)
    finally:
        conn.close()


def same_result(rows_a, rows_b):
    """True if two results hold the same rows, ignoring row order."""
    if rows_a is None or rows_b is None:
        return False
    return Counter(map(repr, rows_a)) == Counter(map(repr, rows_b))


def execution_match(db_path, pred_sql, gold_sql):
    """Execution accuracy for one example: 1 if results match, else 0. Also returns the error."""
    gold_rows, gold_err = run_sql(db_path, gold_sql)
    pred_rows, pred_err = run_sql(db_path, pred_sql)
    return int(gold_err is None and same_result(pred_rows, gold_rows)), pred_err


def get_schema(db_path, max_chars=3000):
    """The CREATE TABLE statements of a database, as the model will see them."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    rows = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL "
        "AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    conn.close()
    schema = "\n\n".join(r[0].strip() for r in rows)
    return schema[:max_chars]  # keeps very large BIRD schemas inside our token budget


def extract_sql(text):
    """Pull the SQL out of what the model wrote (it sometimes adds ```sql fences)."""
    if "```" in text:
        parts = text.split("```")
        if len(parts) >= 2:
            text = parts[1]
            if text.lower().startswith("sql"):
                text = text[3:]
    return text.strip().split(";")[0].strip() + ";"