"""Import CKU knowledge assets without conflating them with visual assets.

CKU's S01 (TermOnline) records are non-commercial research-only and must not be
redistributed. Public mode exports/imports only S02-S05 records and stamps every
row with public_safe. Private mode can index the full archive locally; its output
must stay outside the public repository.
"""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import zipfile

PUBLIC_SOURCES = ("S02", "S03", "S04", "S05")
RESTRICTED_SOURCES = ("S01",)
ASSET_FILE = "06_knowledge_assets/all_assets.jsonl"
RELATION_FILE = "07_knowledge_graph/relations.jsonl"
VISUAL_FILE = "08_visual_semantics/visual_mappings.jsonl"
SOURCES_FILE = "03_source_registry/sources.json"
TAXONOMY_FILE = "02_taxonomy/taxonomy.json"


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class Archive:
    def __init__(self, path):
        self.path = Path(path)
        self.zip = None
        if self.path.is_dir():
            self.root = self.path
        elif self.path.is_file() and zipfile.is_zipfile(self.path):
            self.zip = zipfile.ZipFile(self.path)
            self.root = None
        else:
            raise ValueError("CKU input must be an extracted directory or ZIP")

    def open(self, relative):
        if self.zip:
            try:
                return self.zip.open(relative)
            except KeyError as exc:
                raise ValueError(f"missing CKU file: {relative}") from exc
        path = self.root / relative
        if not path.exists():
            raise ValueError(f"missing CKU file: {relative}")
        return path.open("rb")

    def read_json(self, relative):
        with self.open(relative) as stream:
            try:
                return json.load(stream)
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise ValueError(f"invalid JSON in {relative}: {exc}") from exc

    def iter_jsonl(self, relative):
        with self.open(relative) as stream:
            text = io.TextIOWrapper(stream, encoding="utf-8")
            for line_number, line in enumerate(text, 1):
                if not line.strip():
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSONL {relative}:{line_number}: {exc}") from exc

    def close(self):
        if self.zip:
            self.zip.close()


def _sources_map(registry):
    rows = registry.get("sources") if isinstance(registry, dict) else None
    if isinstance(rows, dict):
        rows = list(rows.values())
    if not isinstance(rows, list):
        raise ValueError("invalid CKU source registry")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("source_id"), str):
            raise ValueError("invalid CKU source record")
        result[row["source_id"]] = row
    return result


def _domain_map(taxonomy):
    domains = taxonomy.get("domains") if isinstance(taxonomy, dict) else taxonomy
    if not isinstance(domains, list):
        raise ValueError("invalid CKU taxonomy")
    result = {}
    rows = []

    def walk(node, parent=None):
        if not isinstance(node, dict) or not isinstance(node.get("id"), str):
            raise ValueError("invalid taxonomy node")
        domain_id = node["id"]
        result[domain_id] = node.get("name", domain_id)
        rows.append({
            "domain_id": domain_id, "parent_id": parent, "level": node.get("level"),
            "name": node.get("name", ""), "name_en": node.get("name_en", ""),
            "path": node.get("path", []),
        })
        for child in node.get("children", []):
            walk(child, domain_id)

    for domain in domains:
        walk(domain)
    return result, rows


def _source_ids(asset):
    ids = asset.get("source_ids")
    if not isinstance(ids, list) or not ids or any(not isinstance(item, str) for item in ids):
        raise ValueError(f"invalid source_ids: {asset.get('asset_id')}")
    return tuple(ids)


def _public_safe(asset, sources):
    ids = _source_ids(asset)
    if any(source_id in RESTRICTED_SOURCES for source_id in ids):
        return False
    for source_id in ids:
        if source_id not in PUBLIC_SOURCES:
            return False
        license_text = str(sources.get(source_id, {}).get("license", ""))
        if not license_text:
            return False
    return True


def _asset_row(asset, domains, public_safe):
    source_ids = _source_ids(asset)
    source_licenses = asset.get("source_license") or []
    if not isinstance(source_licenses, list):
        raise ValueError(f"invalid source_license: {asset.get('asset_id')}")
    name_zh = asset.get("canonical_name_zh") or ""
    name_en = asset.get("canonical_name_en") or ""
    if not name_zh and not name_en:
        raise ValueError(f"asset without name: {asset.get('asset_id')}")
    domain = str(asset.get("primary_domain") or "")
    return {
        "asset_id": asset["asset_id"],
        "name_zh": name_zh,
        "name_en": name_en,
        "asset_type": asset.get("asset_type", ""),
        "primary_domain": domain,
        "domain_name": domains.get(domain, ""),
        "definition_zh": asset.get("definition_zh", ""),
        "definition_en": asset.get("definition_en", ""),
        "verification_status": asset.get("verification_status", "UNVERIFIED"),
        "confidence": asset.get("confidence_level", 0.0),
        "language": asset.get("language", ""),
        "source_ids": json.dumps(source_ids, ensure_ascii=False),
        "source_licenses": json.dumps(source_licenses, ensure_ascii=False),
        "visual_mappings": json.dumps(asset.get("visual_mappings", []), ensure_ascii=False),
        "provenance": json.dumps(asset.get("provenance", {}), ensure_ascii=False),
        "payload": json.dumps(asset, ensure_ascii=False),
        "public_safe": 1 if public_safe else 0,
    }


SCHEMA = """
CREATE TABLE IF NOT EXISTS cku_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS cku_sources (
    source_id TEXT PRIMARY KEY, name TEXT, url TEXT, license TEXT, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cku_taxonomy (
    domain_id TEXT PRIMARY KEY, parent_id TEXT, level INTEGER, name TEXT,
    name_en TEXT, path TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cku_assets (
    asset_id TEXT PRIMARY KEY, name_zh TEXT, name_en TEXT, asset_type TEXT,
    primary_domain TEXT, domain_name TEXT, definition_zh TEXT, definition_en TEXT,
    verification_status TEXT NOT NULL, confidence REAL, language TEXT,
    source_ids TEXT NOT NULL, source_licenses TEXT NOT NULL, visual_mappings TEXT NOT NULL,
    provenance TEXT NOT NULL, payload TEXT NOT NULL, public_safe INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS cku_relations (
    relation_id TEXT PRIMARY KEY, source_asset_id TEXT NOT NULL, target_asset_id TEXT NOT NULL,
    relation_type TEXT NOT NULL, relation_class TEXT, evidence TEXT, source_reference TEXT,
    verification_status TEXT, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS cku_visual_mappings (
    mapping_id TEXT PRIMARY KEY, source_asset_id TEXT NOT NULL, short_label TEXT,
    public_safe INTEGER NOT NULL, payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS cku_assets_domain ON cku_assets(primary_domain);
CREATE INDEX IF NOT EXISTS cku_assets_public ON cku_assets(public_safe);
"""


def import_cku(cku_path, sqlite_path, public_out=None, mode="public", limit=None):
    if mode not in {"public", "private"}:
        raise ValueError("mode must be public or private")
    if limit is not None and (type(limit) is not int or limit <= 0):
        raise ValueError("limit must be a positive integer")
    archive = Archive(cku_path)
    sqlite_path = Path(sqlite_path)
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    public_out = Path(public_out) if public_out else None
    if public_out:
        public_out.mkdir(parents=True, exist_ok=True)
    sources = _sources_map(archive.read_json(SOURCES_FILE))
    domains, taxonomy_rows = _domain_map(archive.read_json(TAXONOMY_FILE))
    accepted = public_count = restricted_count = relation_count = visual_count = 0
    public_ids = set()
    public_domains = set()
    seen_ids = set()
    temp_public = None
    public_path = None
    public_stream = None
    public_raw = None
    public_relations = []

    try:
        if public_out:
            public_path = public_out / "knowledge_assets.public.jsonl.gz"
            temp_public = public_path.with_suffix(".tmp")
            public_raw = temp_public.open("wb")
            public_stream = gzip.GzipFile(filename="", mode="wb", fileobj=public_raw, mtime=0)

        with closing(sqlite3.connect(sqlite_path)) as db:
            db.executescript(SCHEMA)
            with db:
                for table in ("cku_sources", "cku_taxonomy", "cku_assets", "cku_relations", "cku_visual_mappings"):
                    db.execute(f"DELETE FROM {table}")
                for source_id, source in sorted(sources.items()):
                    db.execute(
                        "INSERT INTO cku_sources VALUES (?,?,?,?,?)",
                        (source_id, source.get("source_name", ""), source.get("source_url", ""),
                         source.get("license", ""), json.dumps(source, ensure_ascii=False)),
                    )
                for row in taxonomy_rows:
                    db.execute(
                        "INSERT INTO cku_taxonomy VALUES (?,?,?,?,?,?)",
                        (row["domain_id"], row["parent_id"], row["level"], row["name"],
                         row["name_en"], json.dumps(row["path"], ensure_ascii=False)),
                    )
                for asset in archive.iter_jsonl(ASSET_FILE):
                    if not isinstance(asset, dict) or not isinstance(asset.get("asset_id"), str):
                        raise ValueError("invalid CKU asset record")
                    if asset["asset_id"] in seen_ids:
                        raise ValueError(f"duplicate CKU asset: {asset['asset_id']}")
                    seen_ids.add(asset["asset_id"])
                    safe = _public_safe(asset, sources)
                    if mode == "public" and not safe:
                        restricted_count += 1
                        continue
                    if asset["asset_id"] in domains:  # impossible, but fail clearly on namespace collision
                        raise ValueError("CKU asset ID collides with a taxonomy ID")
                    row = _asset_row(asset, domains, safe)
                    db.execute(
                        "INSERT INTO cku_assets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (row["asset_id"], row["name_zh"], row["name_en"], row["asset_type"],
                         row["primary_domain"], row["domain_name"], row["definition_zh"],
                         row["definition_en"], row["verification_status"], row["confidence"],
                         row["language"], row["source_ids"], row["source_licenses"],
                         row["visual_mappings"], row["provenance"], row["payload"], row["public_safe"]),
                    )
                    accepted += 1
                    if safe:
                        public_count += 1
                        public_ids.add(asset["asset_id"])
                        public_domains.add(row["primary_domain"])
                        if public_stream:
                            public_stream.write((json.dumps(asset, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
                    elif mode == "private":
                        restricted_count += 1
                    if limit and accepted >= limit:
                        break
                # Relations: public mode only keeps relations whose both ends are public.
                for relation in archive.iter_jsonl(RELATION_FILE):
                    if not isinstance(relation, dict):
                        raise ValueError("invalid CKU relation record")
                    if mode == "public" and (relation.get("source_asset_id") not in public_ids or relation.get("target_asset_id") not in public_ids):
                        continue
                    if mode == "public":
                        public_relations.append(relation)
                    db.execute(
                        "INSERT INTO cku_relations VALUES (?,?,?,?,?,?,?,?,?)",
                        (relation.get("relation_id", ""), relation.get("source_asset_id", ""),
                         relation.get("target_asset_id", ""), relation.get("relation_type", ""),
                         relation.get("relation_class", ""), relation.get("evidence", ""),
                         relation.get("source_reference", ""), relation.get("verification_status", ""),
                         json.dumps(relation, ensure_ascii=False)),
                    )
                    relation_count += 1
                for mapping in archive.iter_jsonl(VISUAL_FILE):
                    if not isinstance(mapping, dict):
                        raise ValueError("invalid CKU visual mapping")
                    source_id = mapping.get("source_asset_id", "")
                    if mode == "public" and source_id not in public_ids:
                        continue
                    db.execute(
                        "INSERT INTO cku_visual_mappings VALUES (?,?,?,?,?)",
                        (mapping.get("mapping_id", ""), source_id, mapping.get("short_label", ""),
                         1 if source_id in public_ids else 0, json.dumps(mapping, ensure_ascii=False)),
                    )
                    visual_count += 1
                db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('mode',?)", (mode,))
                db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('imported_at',?)", (_now(),))
                db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('asset_count',?)", (str(accepted),))
                db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('public_count',?)", (str(public_count),))
                db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('restricted_count',?)", (str(restricted_count),))
                db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('visual_mapping_count',?)", (str(visual_count),))
                db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('relation_count',?)", (str(relation_count),))
            try:
                db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS cku_fts USING fts5(asset_id UNINDEXED, search_text, tokenize='trigram')")
                db.execute("DELETE FROM cku_fts")
                db.executemany(
                    "INSERT INTO cku_fts VALUES (?,?)",
                    [(row[0], " ".join(str(value or "") for value in row[1:]) + " " + row[3])
                     for row in db.execute("SELECT asset_id,name_zh,name_en,domain_name,definition_zh,definition_en FROM cku_assets")],
                )
                fts = True
            except sqlite3.OperationalError:
                fts = False
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('fts5_trigram',?)", ("1" if fts else "0",))
        if public_stream:
            public_stream.close()
            public_stream = None
            if public_raw:
                public_raw.close()
                public_raw = None
            if temp_public.exists():
                temp_public.replace(public_path)
            sources_public = {key: value for key, value in sources.items() if key in PUBLIC_SOURCES}
            (public_out / "sources.public.json").write_text(
                json.dumps({"sources": sources_public}, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            taxonomy_path = public_out / "taxonomy.json"
            taxonomy_path.write_text(
                json.dumps(archive.read_json(TAXONOMY_FILE), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            relations_path = public_out / "relations.public.jsonl.gz"
            with relations_path.open("wb") as raw:
                with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as stream:
                    for relation in public_relations:
                        stream.write((json.dumps(relation, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
            manifest = {
                "schema_version": 1,
                "imported_at": _now(),
                "mode": "public",
                "asset_count": public_count,
                "restricted_excluded": restricted_count,
                "source_ids": list(PUBLIC_SOURCES),
                "domains_covered": sorted(public_domains),
                "relations": relation_count,
                "visual_mappings": visual_count,
                "file": public_path.name,
                "sha256": hashlib.sha256(public_path.read_bytes()).hexdigest(),
                "bytes": public_path.stat().st_size,
                "relations_file": relations_path.name,
                "relations_sha256": hashlib.sha256(relations_path.read_bytes()).hexdigest(),
                "taxonomy_file": taxonomy_path.name,
                "taxonomy_sha256": hashlib.sha256(taxonomy_path.read_bytes()).hexdigest(),
                "licenses": {key: sources[key].get("license", "") for key in PUBLIC_SOURCES},
                "notice": "Public CKU subset. It contains S02-S05 only; S01 TermOnline rows are excluded. Knowledge assets are not visual assets and are not expert-verified.",
            }
            (public_out / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            license_lines = [
                "# CKU public subset licenses",
                "",
                "This dataset contains only CKU sources S02-S05. S01 TermOnline content is intentionally excluded.",
                "",
            ]
            for key in PUBLIC_SOURCES:
                source = sources[key]
                license_lines += [
                    f"## {key} — {source.get('source_name', '')}",
                    "",
                    f"- URL: {source.get('source_url', '')}",
                    f"- License: {source.get('license', '')}",
                    f"- Attribution: {source.get('attribution_requirement', '')}",
                    "",
                ]
            (public_out / "LICENSES.md").write_text("\n".join(license_lines), encoding="utf-8")
            (public_out / "ATTRIBUTION.md").write_text(
                "# CKU public subset attribution\n\n"
                "This subset uses NCBI MeSH (public domain), Gene Ontology (CC BY 4.0), "
                "PubChem (public domain) and GBIF (CC BY 4.0 backbone).\n\n"
                "Source records and licenses are in `sources.public.json`, `LICENSES.md` and `MANIFEST.json`. "
                "S01 TermOnline records are intentionally excluded.\n",
                encoding="utf-8",
            )
        return {
            "sqlite": str(sqlite_path),
            "mode": mode,
            "assets": accepted,
            "public_assets": public_count,
            "restricted_excluded_or_indexed": restricted_count,
            "relations": relation_count,
            "visual_mappings": visual_count,
            "public_dataset": str(public_path) if public_path else None,
            "notice": "Knowledge assets are not visual assets; no VERIFIED status is implied.",
        }
    finally:
        if public_stream is not None:
            public_stream.close()
        if public_raw is not None and not public_raw.closed:
            public_raw.close()
        if temp_public and temp_public.exists():
            temp_public.unlink()
        archive.close()


def build_public_db(public_dir, sqlite_path):
    """Rebuild a searchable SQLite DB from the self-contained public dataset."""
    public_dir = Path(public_dir)
    required = ("knowledge_assets.public.jsonl.gz", "sources.public.json", "taxonomy.json", "relations.public.jsonl.gz")
    for name in required:
        if not (public_dir / name).exists():
            raise ValueError(f"missing public dataset file: {name}")
    registry = json.loads((public_dir / "sources.public.json").read_text(encoding="utf-8"))
    sources = _sources_map(registry)
    taxonomy = json.loads((public_dir / "taxonomy.json").read_text(encoding="utf-8"))
    domains, taxonomy_rows = _domain_map(taxonomy)
    sqlite_path = Path(sqlite_path)
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    asset_count = relation_count = 0
    with closing(sqlite3.connect(sqlite_path)) as db:
        db.executescript(SCHEMA)
        with db:
            for table in ("cku_sources", "cku_taxonomy", "cku_assets", "cku_relations", "cku_visual_mappings"):
                db.execute(f"DELETE FROM {table}")
            for source_id, source in sorted(sources.items()):
                db.execute("INSERT INTO cku_sources VALUES (?,?,?,?,?)",
                           (source_id, source.get("source_name", ""), source.get("source_url", ""),
                            source.get("license", ""), json.dumps(source, ensure_ascii=False)))
            for row in taxonomy_rows:
                db.execute("INSERT INTO cku_taxonomy VALUES (?,?,?,?,?,?)",
                           (row["domain_id"], row["parent_id"], row["level"], row["name"],
                            row["name_en"], json.dumps(row["path"], ensure_ascii=False)))
            with gzip.open(public_dir / "knowledge_assets.public.jsonl.gz", "rt", encoding="utf-8") as stream:
                for line in stream:
                    if not line.strip():
                        continue
                    asset = json.loads(line)
                    if not _public_safe(asset, sources):
                        raise ValueError(f"restricted asset in public dataset: {asset.get('asset_id')}")
                    row = _asset_row(asset, domains, True)
                    db.execute(
                        "INSERT INTO cku_assets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (row["asset_id"], row["name_zh"], row["name_en"], row["asset_type"],
                         row["primary_domain"], row["domain_name"], row["definition_zh"],
                         row["definition_en"], row["verification_status"], row["confidence"],
                         row["language"], row["source_ids"], row["source_licenses"],
                         row["visual_mappings"], row["provenance"], row["payload"], 1),
                    )
                    asset_count += 1
            with gzip.open(public_dir / "relations.public.jsonl.gz", "rt", encoding="utf-8") as stream:
                for line in stream:
                    if not line.strip():
                        continue
                    relation = json.loads(line)
                    db.execute(
                        "INSERT INTO cku_relations VALUES (?,?,?,?,?,?,?,?,?)",
                        (relation.get("relation_id", ""), relation.get("source_asset_id", ""),
                         relation.get("target_asset_id", ""), relation.get("relation_type", ""),
                         relation.get("relation_class", ""), relation.get("evidence", ""),
                         relation.get("source_reference", ""), relation.get("verification_status", ""),
                         json.dumps(relation, ensure_ascii=False)),
                    )
                    relation_count += 1
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('mode','public')")
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('asset_count',?)", (str(asset_count),))
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('public_count',?)", (str(asset_count),))
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('restricted_count','0')")
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('relation_count',?)", (str(relation_count),))
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('visual_mapping_count','0')")
            try:
                db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS cku_fts USING fts5(asset_id UNINDEXED, search_text, tokenize='trigram')")
                db.execute("DELETE FROM cku_fts")
                db.executemany("INSERT INTO cku_fts VALUES (?,?)",
                               [(row[0], " ".join(str(value or "") for value in row[1:])) for row in
                                db.execute("SELECT asset_id,name_zh,name_en,domain_name,definition_zh,definition_en FROM cku_assets")])
                fts = True
            except sqlite3.OperationalError:
                fts = False
            db.execute("INSERT OR REPLACE INTO cku_meta VALUES ('fts5_trigram',?)", ("1" if fts else "0",))
    return {"sqlite": str(sqlite_path), "assets": asset_count, "relations": relation_count, "mode": "public",
            "notice": "Rebuilt from the public CKU subset only; no S01 content."}


def _connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db


def search(path, query, limit=20, public_only=True):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be non-empty")
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError("limit must be 1..200")
    with closing(_connect(path)) as db:
        meta = {row["key"]: row["value"] for row in db.execute("SELECT key,value FROM cku_meta")}
        fts = meta.get("fts5_trigram") == "1" and len(query.strip()) >= 3
        if fts:
            sql = "SELECT a.payload FROM cku_fts f JOIN cku_assets a ON a.asset_id=f.asset_id WHERE cku_fts MATCH ?"
            params = ['"' + query.replace('"', '""') + '"']
            if public_only:
                sql += " AND a.public_safe=1"
            sql += " ORDER BY a.asset_id LIMIT ?"
            params.append(limit)
            try:
                rows = [json.loads(row[0]) for row in db.execute(sql, params)]
                return {"query": query, "count": len(rows), "items": rows, "matched_by": "fts5_trigram"}
            except sqlite3.OperationalError:
                pass
        sql = "SELECT payload FROM cku_assets WHERE (instr(lower(name_zh), lower(?)) > 0 OR instr(lower(name_en), lower(?)) > 0 OR instr(lower(definition_zh), lower(?)) > 0 OR instr(lower(definition_en), lower(?)) > 0)"
        params = [query, query, query, query]
        if public_only:
            sql += " AND public_safe=1"
        sql += " ORDER BY asset_id LIMIT ?"
        params.append(limit)
        rows = [json.loads(row[0]) for row in db.execute(sql, params)]
        return {"query": query, "count": len(rows), "items": rows, "matched_by": "substring_fallback"}


def stats(path):
    with closing(_connect(path)) as db:
        meta = {row["key"]: row["value"] for row in db.execute("SELECT key,value FROM cku_meta")}
        counts = {}
        for table in ("cku_assets", "cku_relations", "cku_visual_mappings", "cku_sources", "cku_taxonomy"):
            counts[table] = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        public = db.execute("SELECT COUNT(*) FROM cku_assets WHERE public_safe=1").fetchone()[0]
        restricted = db.execute("SELECT COUNT(*) FROM cku_assets WHERE public_safe=0").fetchone()[0]
        domains = db.execute("SELECT COUNT(DISTINCT primary_domain) FROM cku_assets").fetchone()[0]
    return {"mode": meta.get("mode"), "counts": counts, "public_assets": public,
            "restricted_assets": restricted, "domains": domains,
            "fts5_trigram": meta.get("fts5_trigram") == "1",
            "notice": "CKU knowledge assets only. S01 rows are non-redistributable; visual assets are separate."}


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("--cku", required=True, help="CKU extracted directory or ZIP")
    build.add_argument("--out-sqlite", required=True)
    build.add_argument("--out-public")
    build.add_argument("--mode", choices=("public", "private"), default="public")
    build.add_argument("--limit", type=int)
    public_build = sub.add_parser("build-public")
    public_build.add_argument("--dataset", required=True)
    public_build.add_argument("--out-sqlite", required=True)
    search_p = sub.add_parser("search")
    search_p.add_argument("--db", required=True)
    search_p.add_argument("query")
    search_p.add_argument("--limit", type=int, default=20)
    search_p.add_argument("--include-restricted", action="store_true")
    stats_p = sub.add_parser("stats")
    stats_p.add_argument("--db", required=True)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            result = import_cku(args.cku, args.out_sqlite, args.out_public, args.mode, args.limit)
        elif args.command == "build-public":
            result = build_public_db(args.dataset, args.out_sqlite)
        elif args.command == "search":
            result = search(args.db, args.query, args.limit, not args.include_restricted)
        else:
            result = stats(args.db)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
