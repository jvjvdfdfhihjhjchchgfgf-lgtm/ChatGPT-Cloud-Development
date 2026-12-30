from contextlib import closing
import json
import sqlite3
from pathlib import Path

REQUIRED = ("asset_id", "name", "domain", "category", "visual_features", "source_type")

def validate(asset):
    if not isinstance(asset, dict):
        raise ValueError("asset must be an object")
    for key in REQUIRED:
        if key not in asset:
            raise ValueError(f"missing {key}")
    for key in ("asset_id", "name", "domain", "category", "source_type"):
        if not isinstance(asset[key], str) or not asset[key].strip():
            raise ValueError(f"invalid {key}")
    features = asset["visual_features"]
    if not isinstance(features, list) or not features or any(not isinstance(x, str) or not x.strip() for x in features):
        raise ValueError("invalid visual_features")
    return asset

def load_assets(directory):
    assets, ids = [], set()
    for path in sorted(Path(directory).glob("*.json")):
        records = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            raise ValueError(f"expected array: {path}")
        for asset in records:
            validate(asset)
            if asset["asset_id"] in ids:
                raise ValueError(f"duplicate id: {asset['asset_id']}")
            ids.add(asset["asset_id"])
            assets.append(asset)
    if not assets:
        raise ValueError("no assets")
    return assets

def build_database(assets, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS assets (id TEXT PRIMARY KEY, name TEXT NOT NULL, domain TEXT NOT NULL, payload TEXT NOT NULL)")
        with db:
            db.execute("DELETE FROM assets")
            for a in assets:
                validate(a)
                db.execute("INSERT INTO assets VALUES (?, ?, ?, ?)", (a["asset_id"], a["name"], a["domain"], json.dumps(a, ensure_ascii=False)))
    return path

def search(path, term):
    with closing(sqlite3.connect(path)) as db:
        rows = db.execute("SELECT payload FROM assets WHERE instr(payload, ?) > 0 ORDER BY id", (term,)).fetchall()
    return [json.loads(row[0]) for row in rows]
