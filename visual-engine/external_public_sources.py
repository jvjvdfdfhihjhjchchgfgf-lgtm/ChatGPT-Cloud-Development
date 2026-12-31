"""Fetch public-domain / open-license metadata for the nine missing visual domains.

Only metadata is stored; no source images are downloaded or redistributed.
Each adapter records its source URL, license note and attribution.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import re
import time
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "data" / "public-external" / "assets.jsonl"
OUTPUT_WAVE2 = ROOT / "data" / "public-external" / "assets_wave2.jsonl"
UA = "visual-engine-research/1.0 (public metadata; local research)"
TARGET_PER_DOMAIN = 10
RETRIES = 4
TIMEOUT = 45

SOURCES = {
    "S06": {
        "name": "NASA Images API",
        "url": "https://images.nasa.gov/",
        "license": "public_domain",
        "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
        "note": "NASA content is generally not copyrighted and may be used without permission; some third-party material may carry restrictions.",
    },
    "S07": {
        "name": "Cleveland Museum of Art Open Access",
        "url": "https://openaccess-api.clevelandart.org/",
        "license": "CC0",
        "license_url": "https://www.clevelandart.org/open-access",
        "note": "Cleveland Museum of Art Open Access metadata and images are CC0.",
    },
    "S08": {
        "name": "Project Gutenberg via Gutendex",
        "url": "https://www.gutenberg.org/",
        "license": "public_domain_us",
        "license_url": "https://www.gutenberg.org/policy/license.html",
        "note": "Project Gutenberg ebooks are public domain in the United States; check local jurisdiction before reuse.",
    },
    "S09": {
        "name": "OpenAlex",
        "url": "https://openalex.org/",
        "license": "CC0",
        "license_url": "https://openalex.org/about",
        "note": "OpenAlex metadata is released under CC0; work abstracts are short excerpts used only as knowledge anchors.",
    },
}

DOMAIN_PLAN = {
    "天体物理": {"source": "S06", "queries": ["nebula", "galaxy", "supernova", "black hole", "star cluster", "milky way"]},
    "海洋科学": {"source": "S09", "queries": ["oceanography", "marine science", "ocean"]},
    "建筑空间": {"source": "S09", "queries": ["architecture", "architectural design", "urban space"]},
    "高级时装": {"source": "S09", "queries": ["fashion design", "costume", "textile design"]},
    "东方幻想": {"source": "S07", "queries": ["Chinese art", "Japanese art"]},
    "哲学意识": {"source": "S09", "queries": ["philosophy of mind"]},
    "未来科幻": {"source": "S09", "queries": ["science fiction"]},
    "量子物理": {"source": "S09", "queries": ["quantum physics"]},
    "数学拓扑": {"source": "S09", "queries": ["topology"]},
    "生成艺术": {"source": "S09", "queries": ["generative art"]},
}


def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _get_json(url, retries=RETRIES):
    last = None
    for attempt in range(retries):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return json.load(response)
        except Exception as exc:  # network/API errors are retried, then surfaced
            last = exc
            time.sleep(2 + attempt * 2)
    raise ValueError(f"request failed: {url}: {last}")


def _clean(text, limit=420):
    text = html.unescape(re.sub(r"<[^>]+>", " ", str(text or "")))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def _asset_id(source_key, identifier):
    digest = hashlib.sha1(str(identifier).encode("utf-8")).hexdigest()[:10].upper()
    return f"EXT-{source_key}-{digest}"


def _base(domain, source_key, name_en, definition, url, identifier, attribution, extra=None):
    source = SOURCES[source_key]
    item = {
        "asset_id": _asset_id(source_key, identifier),
        "name_en": _clean(name_en, 200),
        "name_zh": "",
        "primary_domain": domain,
        "definition_en": _clean(definition, 420),
        "source_ids": [source_key],
        "source_licenses": [f"{source_key}:{source['license']}"],
        "source_url": url,
        "license_url": source["license_url"],
        "attribution": attribution,
        "retrieved_at": _now(),
        "source_record": extra or {},
    }
    return item


def _nasa(domain, queries, target):
    items = []
    seen = set()
    for query in queries:
        url = "https://images-api.nasa.gov/search?" + urllib.parse.urlencode(
            {"q": query, "media_type": "image", "page_size": 100}
        )
        data = _get_json(url)
        for row in data.get("collection", {}).get("items", []):
            meta = (row.get("data") or [{}])[0]
            nasa_id = meta.get("nasa_id")
            title = meta.get("title")
            if not nasa_id or not title or nasa_id in seen:
                continue
            seen.add(nasa_id)
            description = meta.get("description") or meta.get("description_508") or title
            attribution = meta.get("secondary_creator") or meta.get("center") or "NASA"
            items.append(_base(
                domain, "S06", title, description,
                f"https://images.nasa.gov/details/{urllib.parse.quote(nasa_id)}",
                nasa_id, f"NASA / {attribution}",
                {"nasa_id": nasa_id, "center": meta.get("center"), "date_created": meta.get("date_created"), "query": query},
            ))
            if len(items) >= target:
                return items
    return items


def _cleveland(domain, queries, target, params=None):
    items, seen = [], set()
    for query in queries:
        query_params = {"q": query, "cc0": "1", "limit": 100, **(params or {})}
        url = "https://openaccess-api.clevelandart.org/api/artworks/?" + urllib.parse.urlencode(query_params)
        data = _get_json(url)
        for row in data.get("data", []):
            if row.get("share_license_status") != "CC0":
                continue
            identifier = str(row.get("id") or row.get("accession_number") or "")
            title = row.get("title")
            if not identifier or not title or identifier in seen:
                continue
            seen.add(identifier)
            parts = [title, row.get("creation_date"), row.get("culture"), row.get("technique"), row.get("department")]
            definition = ". ".join(_clean(part, 120) for part in parts if part)
            items.append(_base(
                domain, "S07", title, definition,
                row.get("url") or f"https://clevelandart.org/art/{row.get('accession_number', '')}",
                identifier, f"The Cleveland Museum of Art, {row.get('accession_number', '')} (CC0)",
                {"accession_number": row.get("accession_number"), "department": row.get("department"), "type": row.get("type"), "query": query},
            ))
            if len(items) >= target:
                return items
    return items


def _gutendex(domain, queries, target):
    items, seen = [], set()
    for query in queries:
        url = "https://gutendex.com/books?" + urllib.parse.urlencode({"search": query})
        data = _get_json(url)
        for row in data.get("results", []):
            identifier = str(row.get("id") or "")
            title = row.get("title")
            if not identifier or not title or identifier in seen:
                continue
            seen.add(identifier)
            authors = ", ".join(author.get("name", "") for author in row.get("authors", [])) or "Project Gutenberg"
            summaries = row.get("summaries") or []
            definition = summaries[0] if summaries else " ".join([title, authors, *row.get("subjects", [])])
            items.append(_base(
                domain, "S08", title, definition,
                f"https://www.gutenberg.org/ebooks/{identifier}",
                identifier, f"Project Gutenberg ebook #{identifier}; {authors}",
                {"gutenberg_id": row.get("id"), "authors": row.get("authors", []), "subjects": row.get("subjects", []), "query": query},
            ))
            if len(items) >= target:
                return items
    return items


def _abstract(inverted):
    if not isinstance(inverted, dict):
        return ""
    positions = {}
    for word, indexes in inverted.items():
        for index in indexes:
            positions[index] = word
    return " ".join(positions[index] for index in sorted(positions))


def _openalex(domain, queries, target):
    items, seen = [], set()
    for query in queries:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
            {"search": query, "per-page": 100, "filter": "has_abstract:true"}
        )
        data = _get_json(url)
        for row in data.get("results", []):
            identifier = str(row.get("id") or "")
            title = row.get("display_name") or row.get("title")
            if not identifier or not title or identifier in seen:
                continue
            seen.add(identifier)
            abstract = _abstract(row.get("abstract_inverted_index"))
            definition = abstract or f"{title} ({row.get('publication_year', '')})"
            work_url = row.get("doi") or identifier
            authors = ", ".join(
                item.get("author", {}).get("display_name", "")
                for item in row.get("authorships", [])[:3]
            )
            items.append(_base(
                domain, "S09", title, definition,
                work_url, identifier, f"OpenAlex metadata; {authors or 'authors listed at source'}",
                {"openalex_id": identifier, "doi": row.get("doi"), "publication_year": row.get("publication_year"), "query": query},
            ))
            if len(items) >= target:
                return items
    return items


ADAPTERS = {"S06": _nasa, "S07": _cleveland, "S08": _gutendex, "S09": _openalex}


def fetch_all(output=OUTPUT, target=TARGET_PER_DOMAIN, domains=None):
    selected = {name: config for name, config in DOMAIN_PLAN.items() if not domains or name in domains}
    rows = []
    for domain, config in selected.items():
        adapter = ADAPTERS[config["source"]]
        if config["source"] == "S07":
            items = adapter(domain, config["queries"], target, config.get("params"))
        else:
            items = adapter(domain, config["queries"], target)
        if len(items) < target:
            raise ValueError(f"{domain}: only fetched {len(items)} records; need {target}")
        rows.extend(items)
        time.sleep(1)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in rows) + "\n", encoding="utf-8")
    return {"assets": len(rows), "domains": sorted(selected), "output": str(output), "target_per_domain": target}


def load_assets(path=OUTPUT):
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid external asset line {number}: {exc}") from exc
        for key in ("asset_id", "name_en", "primary_domain", "definition_en", "source_ids", "source_licenses", "source_url"):
            if key not in item:
                raise ValueError(f"external asset {number} missing {key}")
        rows.append(item)
    ids = [item["asset_id"] for item in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate external asset_id")
    return rows


def load_all_assets(paths=(OUTPUT, OUTPUT_WAVE2)):
    rows, seen = [], set()
    for path in paths:
        for item in load_assets(path):
            if item["asset_id"] in seen:
                continue
            seen.add(item["asset_id"])
            rows.append(item)
    return rows


def fetch_wave2(output=OUTPUT_WAVE2, target_per_domain=50, existing_path=OUTPUT):
    existing = load_assets(existing_path)
    existing_by_domain = {}
    for item in existing:
        existing_by_domain.setdefault(item["primary_domain"], []).append(item)
    rows = []
    for domain, config in DOMAIN_PLAN.items():
        need = target_per_domain - len(existing_by_domain.get(domain, []))
        if need <= 0:
            continue
        adapter = ADAPTERS[config["source"]]
        fetch_target = target_per_domain + 20
        if config["source"] == "S07":
            items = adapter(domain, config["queries"], fetch_target, config.get("params"))
        else:
            items = adapter(domain, config["queries"], fetch_target)
        existing_ids = {item["asset_id"] for item in existing_by_domain.get(domain, [])}
        existing_names = {item["name_en"].strip().lower() for item in existing_by_domain.get(domain, [])}
        picked = []
        for item in items:
            name = item["name_en"].strip().lower()
            if item["asset_id"] in existing_ids or name in existing_names:
                continue
            existing_ids.add(item["asset_id"])
            existing_names.add(name)
            picked.append(item)
            if len(picked) >= need:
                break
        if len(picked) < need:
            raise ValueError(f"{domain}: only found {len(picked)} new records; need {need}")
        rows.extend(picked)
        time.sleep(1)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in rows) + "\n", encoding="utf-8")
    return {"assets": len(rows), "output": str(output), "target_per_domain": target_per_domain}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--target", type=int, default=TARGET_PER_DOMAIN)
    parser.add_argument("--domains", nargs="*")
    parser.add_argument("--wave2", action="store_true")
    args = parser.parse_args(argv)
    try:
        output = args.output or (OUTPUT_WAVE2 if args.wave2 else OUTPUT)
        if args.wave2:
            result = fetch_wave2(output, args.target)
        else:
            result = fetch_all(output, args.target, set(args.domains) if args.domains else None)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
