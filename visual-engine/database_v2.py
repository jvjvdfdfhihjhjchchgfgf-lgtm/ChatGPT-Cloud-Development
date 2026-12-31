"""Multi-table SQLite index for legacy assets, sources, taxonomy and dimensions.

This is a local index, not a formal migration: legacy assets are marked
`is_formal=0` and their original JSON remains the source of truth.
"""
from contextlib import closing
from datetime import datetime, timezone
import argparse
import json
from pathlib import Path
import shutil
import sqlite3

from complete_assets import load_complete_assets
from core import load_assets
from dimension_registry import load_dimensions
from source_registry import load_sources

ROOT = Path(__file__).resolve().parent


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _read(root, relative, default=None):
    path = Path(root) / relative
    if not path.exists():
        if default is not None:
            return default
        raise ValueError(f"missing {relative}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid {relative}: {exc}") from exc


def _categories(root):
    taxonomy = _read(root, "research/taxonomy.json")
    mapping = _read(root, "research/asset-categories.json")
    categories = {}
    domains = {}
    for domain in taxonomy:
        if not isinstance(domain, dict):
            raise ValueError("invalid taxonomy domain")
        domains[domain["domain_id"]] = domain["domain"]
        for category in domain.get("categories", []):
            categories[category["category_id"]] = {
                "domain_id": domain["domain_id"], "name": category["name"],
            }
    return taxonomy, mapping, categories, domains


def _asset_text(asset, category_name):
    return " ".join(str(value) for value in [
        asset.get("asset_id", ""), asset.get("name", ""), asset.get("domain", ""),
        category_name, *asset.get("visual_features", []),
        *asset.get("creative_applications", []), asset.get("definition", ""),
        asset.get("visual_description", ""), *asset.get("aliases", []),
    ]).casefold()


def _formal_visual_assets(root):
    path = Path(root) / "data" / "cku-public" / "visual_assets.jsonl"
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _complete_assets(root):
    path = Path(root) / "data" / "complete-assets" / "visual_assets_v1.jsonl"
    rows = load_complete_assets(path) if path.exists() else []
    legacy_path = Path(root) / "data" / "legacy-migration" / "legacy_assets_v1.jsonl"
    if legacy_path.exists():
        from legacy_migration import load_migrated
        rows = rows + load_migrated(legacy_path)
    return rows


def _complete_text(item):
    research = item.get("research") or {}
    aesthetic = item.get("aesthetic_properties") or {}
    return " ".join(str(value) for value in [
        item.get("asset_id", ""), item.get("canonical_name", ""), item.get("domain", ""),
        item.get("subdomain", "") or "", item.get("definition", ""),
        item.get("visual_description", ""), *item.get("visual_features", []),
        *item.get("dimension_tags", []), *item.get("usage_scenarios", []),
        *item.get("source_refs", []), research.get("fact", ""),
        research.get("creative_translation", ""), aesthetic.get("prompt", ""),
    ]).casefold()


def _formal_visual_text(item):
    return " ".join(str(value) for value in [
        item.get("visual_asset_id", ""), item.get("mapping_id", ""),
        item.get("title", ""), item.get("source_asset_id", ""),
        item.get("definition", ""), item.get("prompt", ""),
        *item.get("source_ids", []), *item.get("visual_features", []),
        *item.get("dimension_tags", []),
    ]).casefold()


SCHEMA_VERSION = 2
SCHEMA_MIGRATIONS = ("v1_single_table", "v2_multitable_index")


def _connect(path):
    db = sqlite3.connect(path, timeout=30.0)
    db.execute("PRAGMA busy_timeout=30000")
    db.execute("PRAGMA foreign_keys=ON")
    return db


def integrity_check(path):
    """Run SQLite integrity and foreign-key checks; no repair is attempted."""
    path = Path(path)
    if not path.exists():
        raise ValueError(f"database missing: {path}")
    try:
        with closing(_connect(path)) as db:
            rows = db.execute("PRAGMA integrity_check").fetchall()
            fk_rows = db.execute("PRAGMA foreign_key_check").fetchall()
    except sqlite3.DatabaseError as exc:
        return {"ok": False, "error": f"corrupted database: {exc}",
                "integrity_check": [], "foreign_key_violations": [],
                "notice": "Restore from a backup or rebuild; a broken database is never silently repaired."}
    ok = len(rows) == 1 and rows[0][0] == "ok" and not fk_rows
    return {
        "ok": ok,
        "integrity_check": [list(row) for row in rows],
        "foreign_key_violations": [list(row) for row in fk_rows],
        "notice": "Read-only SQLite checks; a failing database must be restored from a backup, not silently repaired.",
    }


def restore(path, backup):
    """Replace a database with a verified backup copy."""
    path, backup = Path(path), Path(backup)
    if not backup.exists():
        raise ValueError(f"backup missing: {backup}")
    check = integrity_check(backup)
    if not check["ok"]:
        raise ValueError("backup failed integrity_check; refusing restore")
    path.parent.mkdir(parents=True, exist_ok=True)
    target = path.with_suffix(path.suffix + ".pre-restore")
    if target.exists():
        target.unlink()
    shutil.copy2(backup, target)
    try:
        check = integrity_check(target)
        if not check["ok"]:
            raise ValueError("restored copy failed integrity_check")
        if path.exists():
            path.unlink()
        shutil.move(str(target), str(path))
    except Exception:
        if target.exists() and target != path:
            target.unlink()
        raise
    return {"restored_from": str(backup), "integrity_check": check}


def build(root=ROOT, path=None):
    root = Path(root)
    path = Path(path or root / "build" / "visual-v2.sqlite")
    assets = load_assets(root / "assets")
    sources = load_sources(root)
    dimensions = load_dimensions(root)
    formal_visual_assets = _formal_visual_assets(root)
    complete_assets = _complete_assets(root)
    taxonomy, mapping, categories, domains = _categories(root)
    path.parent.mkdir(parents=True, exist_ok=True)

    with closing(_connect(path)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS domains (domain_id TEXT PRIMARY KEY, name TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS categories (
                    category_id TEXT PRIMARY KEY, domain_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    FOREIGN KEY (domain_id) REFERENCES domains(domain_id)
                );
                CREATE TABLE IF NOT EXISTS assets (
                    asset_id TEXT PRIMARY KEY, name TEXT NOT NULL, domain TEXT NOT NULL,
                    category_id TEXT, category_name TEXT, is_formal INTEGER NOT NULL,
                    record_status TEXT NOT NULL, payload TEXT NOT NULL, search_text TEXT NOT NULL,
                    FOREIGN KEY (category_id) REFERENCES categories(category_id)
                );
                CREATE TABLE IF NOT EXISTS sources (
                    source_id TEXT PRIMARY KEY, title TEXT NOT NULL, organization TEXT,
                    url TEXT NOT NULL, verification_status TEXT NOT NULL, payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS dimensions (
                    dimension_id TEXT PRIMARY KEY, name TEXT NOT NULL, weight REAL NOT NULL,
                    payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS asset_sources (
                    asset_id TEXT NOT NULL, source_id TEXT NOT NULL,
                    PRIMARY KEY (asset_id, source_id),
                    FOREIGN KEY (asset_id) REFERENCES assets(asset_id),
                    FOREIGN KEY (source_id) REFERENCES sources(source_id)
                );
                CREATE TABLE IF NOT EXISTS messages (
                    message_id TEXT PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS concepts (
                    concept_id TEXT PRIMARY KEY, title TEXT NOT NULL, payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS director_plans (
                    plan_id TEXT PRIMARY KEY, concept_id TEXT, payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS evaluations (
                    evaluation_id TEXT PRIMARY KEY, target_id TEXT NOT NULL, payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS formal_visual_assets (
                    visual_asset_id TEXT PRIMARY KEY, mapping_id TEXT NOT NULL,
                    title TEXT NOT NULL, source_asset_id TEXT NOT NULL,
                    source_ids TEXT NOT NULL, source_licenses TEXT NOT NULL,
                    definition TEXT NOT NULL, visual_features TEXT NOT NULL,
                    dimension_tags TEXT NOT NULL, prompt TEXT NOT NULL,
                    negative_prompt TEXT NOT NULL, quality_status TEXT NOT NULL,
                    review_status TEXT NOT NULL, reviewer TEXT NOT NULL,
                    decision_id TEXT NOT NULL, payload TEXT NOT NULL, search_text TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS complete_assets (
                    asset_id TEXT PRIMARY KEY, canonical_name TEXT NOT NULL,
                    domain TEXT NOT NULL, quality_status TEXT NOT NULL,
                    evidence_level TEXT NOT NULL, review_scope TEXT NOT NULL,
                    payload TEXT NOT NULL, search_text TEXT NOT NULL
                );
            """)
            for table in ("messages", "concepts", "director_plans", "evaluations", "asset_sources", "formal_visual_assets", "complete_assets", "assets", "categories", "domains", "sources", "dimensions"):
                db.execute(f"DELETE FROM {table}")
            for domain_id, name in sorted(domains.items()):
                db.execute("INSERT INTO domains VALUES (?,?)", (domain_id, name))
            for category_id, category in sorted(categories.items()):
                db.execute("INSERT INTO categories VALUES (?,?,?)",
                           (category_id, category["domain_id"], category["name"]))
            for asset in assets:
                cid = mapping.get(asset["asset_id"])
                category = categories.get(cid, {"name": "未分类"})
                status = asset.get("research_status") or asset.get("review_status") or "status_unspecified"
                db.execute(
                    "INSERT INTO assets VALUES (?,?,?,?,?,?,?,?,?)",
                    (asset["asset_id"], asset["name"], asset["domain"], cid, category["name"],
                     0, status, json.dumps(asset, ensure_ascii=False),
                     _asset_text(asset, category["name"])),
                )
            for item in formal_visual_assets:
                db.execute(
                    "INSERT INTO formal_visual_assets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (item["visual_asset_id"], item["mapping_id"], item["title"],
                     item["source_asset_id"],
                     json.dumps(item.get("source_ids", []), ensure_ascii=False),
                     json.dumps(item.get("source_licenses", []), ensure_ascii=False),
                     item["definition"],
                     json.dumps(item.get("visual_features", []), ensure_ascii=False),
                     json.dumps(item.get("dimension_tags", []), ensure_ascii=False),
                     item["prompt"], item.get("negative_prompt", ""),
                     item["quality_status"], item["review_status"], item["reviewer"],
                     item["decision_id"],
                     json.dumps(item, ensure_ascii=False), _formal_visual_text(item)),
                )
            for item in complete_assets:
                db.execute(
                    "INSERT INTO complete_assets VALUES (?,?,?,?,?,?,?,?)",
                    (item["asset_id"], item["canonical_name"], item["domain"],
                     item["quality_status"], item["evidence_level"],
                     (item.get("review") or {}).get("review_scope", ""),
                     json.dumps(item, ensure_ascii=False), _complete_text(item)),
                )
            for source in sources:
                db.execute(
                    "INSERT INTO sources VALUES (?,?,?,?,?,?)",
                    (source.source_id, source.title, source.author_or_organization,
                     source.source_url_or_identifier, source.verification_status,
                     json.dumps(source.to_dict(), ensure_ascii=False)),
                )
            for dimension in dimensions:
                db.execute(
                    "INSERT INTO dimensions VALUES (?,?,?,?)",
                    (dimension.dimension_id, dimension.name, dimension.weight,
                     json.dumps(dimension.to_dict(), ensure_ascii=False)),
                )
            db.execute("CREATE TABLE IF NOT EXISTS schema_history (version INTEGER NOT NULL, migration TEXT NOT NULL, applied_at TEXT NOT NULL)")
            for version, migration in enumerate(SCHEMA_MIGRATIONS, 1):
                db.execute(
                    "INSERT OR REPLACE INTO schema_history (version, migration, applied_at) VALUES (?,?,?)",
                    (version, migration, _now()),
                )
            db.execute("INSERT OR REPLACE INTO meta VALUES ('schema_version',?)",
                       (str(SCHEMA_VERSION),))
            db.execute("INSERT OR REPLACE INTO meta VALUES ('formal_asset_count',?)",
                       (str(sum(1 for asset in assets if "evidence_level" in asset)),))
            db.execute("INSERT OR REPLACE INTO meta VALUES ('formal_visual_asset_count',?)",
                       (str(len(formal_visual_assets)),))
            db.execute("INSERT OR REPLACE INTO meta VALUES ('complete_visual_asset_count',?)",
                       (str(len(complete_assets)),))
            fts_available = False
            try:
                db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS asset_fts USING fts5(asset_id UNINDEXED, search_text, tokenize='trigram')")
                db.execute("DELETE FROM asset_fts")
                db.executemany("INSERT INTO asset_fts VALUES (?,?)",
                               [(asset["asset_id"], _asset_text(asset, categories.get(mapping.get(asset["asset_id"]), {"name": ""})["name"])) for asset in assets])
                fts_available = True
            except sqlite3.OperationalError:
                pass
            db.execute("INSERT OR REPLACE INTO meta VALUES ('fts5_trigram',?)", ("1" if fts_available else "0",))
            complete_fts = False
            try:
                db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS complete_fts USING fts5(asset_id UNINDEXED, search_text, tokenize='trigram')")
                db.execute("DELETE FROM complete_fts")
                db.executemany("INSERT INTO complete_fts VALUES (?,?)",
                               [(item["asset_id"], _complete_text(item)) for item in complete_assets])
                complete_fts = True
            except sqlite3.OperationalError:
                pass
            db.execute("INSERT OR REPLACE INTO meta VALUES ('complete_fts5_trigram',?)", ("1" if complete_fts else "0",))
    return path


def _meta(db, key):
    row = db.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
    return row[0] if row else None


def search(path, query, domain=None, limit=50, use_fts=True):
    if not isinstance(query, str):
        raise ValueError("query must be a string")
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be 1..500")
    with closing(_connect(path)) as db:
        db.row_factory = sqlite3.Row
        # The trigram tokenizer cannot match 1–2 character queries; fall back so
        # short Chinese terms such as 珐琅 remain searchable.
        fts = use_fts and _meta(db, "fts5_trigram") == "1" and len(query.strip()) >= 3
        rows = []
        if fts:
            match = '"' + query.replace('"', '""') + '"'
            sql = ("SELECT a.payload FROM asset_fts f JOIN assets a ON a.asset_id=f.asset_id "
                   "WHERE asset_fts MATCH ?")
            params = [match]
            if domain:
                sql += " AND a.domain=?"
                params.append(domain)
            sql += " ORDER BY a.asset_id LIMIT ?"
            params.append(limit)
            try:
                rows = [json.loads(row[0]) for row in db.execute(sql, params).fetchall()]
            except sqlite3.OperationalError:
                fts = False
        if not fts:
            sql = "SELECT payload FROM assets WHERE instr(search_text, ?) > 0"
            params = [query.casefold()]
            if domain:
                sql += " AND domain=?"
                params.append(domain)
            sql += " ORDER BY asset_id LIMIT ?"
            params.append(limit)
            rows = [json.loads(row[0]) for row in db.execute(sql, params).fetchall()]
    return {"query": query, "domain": domain, "count": len(rows), "items": rows, "matched_by": "fts5_trigram" if fts else "substring_fallback"}


def search_formal_visual_assets(path, query, limit=50):
    if not isinstance(query, str):
        raise ValueError("query must be a string")
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be 1..500")
    with closing(_connect(path)) as db:
        rows = [json.loads(row[0]) for row in db.execute(
            "SELECT payload FROM formal_visual_assets WHERE instr(search_text, ?) > 0 "
            "ORDER BY visual_asset_id LIMIT ?", (query.casefold(), limit))]
    return {"query": query, "count": len(rows), "items": rows, "matched_by": "substring"}


def search_complete_assets(path, query, domain=None, limit=50, use_fts=True):
    if not isinstance(query, str):
        raise ValueError("query must be a string")
    if type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("limit must be 1..500")
    with closing(_connect(path)) as db:
        db.row_factory = sqlite3.Row
        fts = use_fts and _meta(db, "complete_fts5_trigram") == "1" and len(query.strip()) >= 3
        rows = []
        matched_by = "substring_fallback"
        if fts:
            match = '"' + query.replace('"', '""') + '"'
            sql = ("SELECT c.payload FROM complete_fts f JOIN complete_assets c ON c.asset_id=f.asset_id "
                   "WHERE complete_fts MATCH ?")
            params = [match]
            if domain:
                sql += " AND c.domain=?"
                params.append(domain)
            sql += " ORDER BY c.asset_id LIMIT ?"
            params.append(limit)
            try:
                rows = [json.loads(row[0]) for row in db.execute(sql, params).fetchall()]
                matched_by = "fts5_trigram"
            except sqlite3.OperationalError:
                rows = []
                fts = False
        if not fts:
            sql = "SELECT payload FROM complete_assets WHERE instr(search_text, ?) > 0"
            params = [query.casefold()]
            if domain:
                sql += " AND domain=?"
                params.append(domain)
            sql += " ORDER BY asset_id LIMIT ?"
            params.append(limit)
            rows = [json.loads(row[0]) for row in db.execute(sql, params).fetchall()]
    return {"query": query, "domain": domain, "count": len(rows), "items": rows, "matched_by": matched_by}


def stats(path):
    with closing(_connect(path)) as db:
        db.row_factory = sqlite3.Row
        counts = {}
        for table in ("assets", "sources", "dimensions", "domains", "categories", "concepts", "director_plans", "evaluations", "asset_sources", "formal_visual_assets", "complete_assets"):
            counts[table] = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        return {
            "counts": counts,
            "schema_version": _meta(db, "schema_version"),
            "fts5_trigram": _meta(db, "fts5_trigram") == "1",
            "complete_fts5_trigram": _meta(db, "complete_fts5_trigram") == "1",
            "formal_asset_count": counts["assets"] if _meta(db, "formal_asset_count") is None else int(_meta(db, "formal_asset_count")),
            "formal_visual_asset_count": counts["formal_visual_assets"],
            "mapping_layer_visual_asset_count": counts["formal_visual_assets"],
            "complete_visual_asset_count": counts["complete_assets"],
            "target_10000": 10000,
            "remaining_to_10000": 10000 - counts["complete_assets"],
            "release_status": "PARTIAL",
            "notice": "SQLite index counts. Legacy rows are not formal assets; only complete_assets count toward the 10,000 target, and mapping-layer rows remain separate.",
        }


def backup(path, target):
    path, target = Path(path), Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with closing(_connect(path)) as source, closing(_connect(target)) as dest:
        source.backup(dest)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "visual-v2.sqlite")
    parser.add_argument("--search")
    parser.add_argument("--domain")
    parser.add_argument("--complete-search")
    parser.add_argument("--complete-domain")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--backup", type=Path)
    parser.add_argument("--restore", type=Path, help="restore the database from a verified backup")
    parser.add_argument("--integrity", action="store_true", help="run SQLite integrity and foreign-key checks")
    args = parser.parse_args()
    try:
        if args.build:
            built = build(args.root, args.output)
        if args.search is not None:
            result = search(args.output, args.search, args.domain, args.limit)
        elif args.complete_search is not None:
            result = search_complete_assets(args.output, args.complete_search, args.complete_domain, args.limit)
        elif args.stats:
            result = stats(args.output)
        elif args.integrity:
            result = integrity_check(args.output)
        elif args.restore is not None:
            result = restore(args.output, args.restore)
        elif args.backup:
            result = {"backup": str(backup(args.output, args.backup))}
        elif args.build:
            result = {"built": str(built), "stats": stats(args.output)}
        else:
            result = {"output": str(args.output), "usage": "use --build, --search, --stats, --backup, --restore or --integrity"}
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
