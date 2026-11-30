"""Sort queries by difficulty and type for error analysis."""
import sqlglot
from sqlglot import exp


def query_features(sql):
    try:
        tree = sqlglot.parse_one(sql, read="sqlite")
    except Exception:
        return {"parse_ok": False}
    selects = list(tree.find_all(exp.Select))
    return {
        "parse_ok": True,
        "joins": len(list(tree.find_all(exp.Join))),
        "nested": len(selects) > 1,
        "group_by": tree.find(exp.Group) is not None,
        "order_by": tree.find(exp.Order) is not None,
        "set_op": tree.find(exp.Union, exp.Intersect, exp.Except) is not None,
    }


def query_type(sql):
    f = query_features(sql)
    if not f["parse_ok"]:
        return "unparsable"
    if f["set_op"]:
        return "set operation"
    if f["nested"]:
        return "nested"
    if f["joins"]:
        return "join"
    if f["group_by"]:
        return "group by"
    return "simple select"


def spider_difficulty(sql):
    """A rough easy/medium/hard/extra label, in the spirit of Spider's official one."""
    f = query_features(sql)
    if not f["parse_ok"]:
        return "unknown"
    score = f["joins"] + 2 * f["nested"] + f["group_by"] + f["order_by"] + 2 * f["set_op"]
    return "easy" if score == 0 else "medium" if score <= 1 else "hard" if score <= 3 else "extra"