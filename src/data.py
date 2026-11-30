"""Load Spider and BIRD into one simple format: a list of dicts."""
import json
from pathlib import Path

from src.sql_utils import get_schema

DATA = Path("data")


def load_spider(split):
    """split = 'train' or 'dev'."""
    root = DATA / "spider"
    files = ["train_spider.json"] if split == "train" else ["dev.json"]
    db_dir = root / "database"
    out = []
    for f in files:
        for ex in json.loads((root / f).read_text(encoding="utf-8")):
            out.append({
                "source": "spider",
                "db_id": ex["db_id"],
                "db_path": str(db_dir / ex["db_id"] / f"{ex['db_id']}.sqlite"),
                "question": ex["question"],
                "evidence": "",
                "gold_sql": ex["query"],
                "difficulty": None,  # filled in later by src.analysis.spider_difficulty
            })
    return out


def load_bird(split):
    """split = 'train' or 'dev'."""
    root = DATA / "bird" / split
    out = []
    for ex in json.loads((root / f"{split}.json").read_text(encoding="utf-8")):
        out.append({
            "source": "bird",
            "db_id": ex["db_id"],
            "db_path": str(root / f"{split}_databases" / ex["db_id"] / f"{ex['db_id']}.sqlite"),
            "question": ex["question"],
            "evidence": ex.get("evidence", ""),
            "gold_sql": ex["SQL"],
            "difficulty": ex.get("difficulty"),  # dev only: simple / moderate / challenging
        })
    return out


_schema_cache = {}


def schema_for(db_path):
    if db_path not in _schema_cache:
        _schema_cache[db_path] = get_schema(db_path)
    return _schema_cache[db_path]