"""How every question is shown to the model. Same format for baseline, SFT, DPO and GRPO."""

SYSTEM = "You are an expert at SQLite. Given a database schema and a question, write one SQLite query that answers it. Reply with the SQL only."


def build_messages(schema, question, evidence=""):
    user = f"Database schema:\n{schema}\n\n"
    if evidence:  # BIRD gives a hint, e.g. "older refers to age > 60"
        user += f"Hint: {evidence}\n\n"
    user += f"Question: {question}"
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user},
    ]