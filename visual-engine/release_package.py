"""Build clean, checksummed pre-release source and data packages.

The output is explicitly PARTIAL: it contains legacy records and must not be
presented as a completed 10,000-asset V1.0 release.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

from database_v2 import build as build_database
from formal_visual_assets import stats as formal_visual_stats
from research_audit import audit

ROOT = Path(__file__).resolve().parent
FORBIDDEN_PARTS = {".git", "build", "__pycache__", ".venv", "venv", "dist"}
SECRET_PATTERNS = (
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def _git_files(repo_root, include_untracked=False):
    cmd = ["git", "-C", str(repo_root), "ls-files"]
    if include_untracked:
        cmd += ["--cached", "--others", "--exclude-standard"]
    try:
        output = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
        return [line for line in output.splitlines() if line]
    except (OSError, subprocess.CalledProcessError):
        # Extracted packages have no .git; walk the local tree instead. The
        # collector still excludes generated/cache directories below.
        files = []
        for path in Path(repo_root).rglob("*"):
            if path.is_file() and ".git" not in path.parts:
                files.append(str(path.relative_to(repo_root)))
        return files


def collect_files(repo_root, relative_root="visual-engine", include_untracked=False):
    repo_root = Path(repo_root)
    root = repo_root / relative_root
    files = []
    for relative in _git_files(repo_root, include_untracked):
        path = repo_root / relative
        if not path.is_file():
            continue
        if path != root and root not in path.parents:
            continue
        rel = path.relative_to(root)
        if any(part in FORBIDDEN_PARTS for part in rel.parts):
            continue
        files.append((path, Path(relative_root) / rel))
    if not files:
        raise ValueError("no tracked project files found")
    return sorted(files, key=lambda item: item[1].as_posix())


def _secret_scan(files):
    for path, _arcname in files:
        if path.suffix.lower() not in {".py", ".md", ".json", ".yml", ".yaml", ".txt", ".html", ".css", ".js", ".csv"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if any(pattern.search(text) for pattern in SECRET_PATTERNS):
            raise ValueError(f"secret-like pattern found in {path.name}; refusing package")


def _write_zip(path, entries):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for source, arcname in sorted(entries, key=lambda item: item[1].as_posix()):
            data = Path(source).read_bytes()
            info = zipfile.ZipInfo(arcname.as_posix(), (1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    return path


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _manifest(files, data_dir):
    rows = []
    for source, arcname in files:
        if data_dir not in arcname.parents and data_dir != arcname.parent:
            continue
        rows.append({"path": arcname.as_posix(), "sha256": _sha256(source), "bytes": source.stat().st_size})
    return rows


def verify_zip(path):
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"archive integrity failure: {bad}")
        names = archive.namelist()
    if not names:
        raise ValueError("empty archive")
    for name in names:
        parts = Path(name).parts
        if any(part in FORBIDDEN_PARTS for part in parts) or name.endswith(".env"):
            raise ValueError(f"forbidden archive entry: {name}")
    return names


def create_release(root=ROOT, out_dir=None, commit=None, ci_run=None, artifact_id=None, include_untracked=False):
    root = Path(root)
    repo_root = root.parent
    out = Path(out_dir or root / "dist")
    out.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    if not commit:
        try:
            commit = subprocess.run(["git", "-C", str(repo_root), "rev-parse", "HEAD"],
                                    check=True, capture_output=True, text=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            commit = "UNVERSIONED-EXTRACTED"
    source_files = collect_files(repo_root, root.name, include_untracked)
    data_files = [
        (path, arcname) for path, arcname in source_files
        if set(arcname.parts[1:2]) & {"assets", "research", "docs", "data"} or arcname.name in {"README.md", "PROJECT_STATE.md", "AGENT_HANDOFF.md", "SECURITY.md"}
    ]
    _secret_scan(source_files)

    source_zip = out / "Visual_Engine_Development_PARTIAL-src.zip"
    data_zip = out / "Visual_Asset_Data_PARTIAL.zip"
    db_path = out / "visual-v2.sqlite"
    build_database(root, db_path)
    _write_zip(source_zip, source_files)
    data_entries = list(data_files) + [(db_path, Path("visual-v2.sqlite"))]
    report = audit(root)
    complete = report.get("complete_visual_assets") or {}
    complete_count = complete.get("complete_visual_assets", 0)
    mapping_path = root / "data" / "cku-public" / "visual_assets.jsonl"
    mapping_count = formal_visual_stats(mapping_path).get("formal_visual_assets", 0) if mapping_path.exists() else 0
    data_manifest = {
        "schema_version": 1,
        "release_status": "PARTIAL",
        "commit": commit,
        "generated_at": generated_at,
        "files": _manifest(data_files, Path(root.name)),
        "database": {"path": "visual-v2.sqlite", "sha256": _sha256(db_path), "bytes": db_path.stat().st_size},
        "counts": {
            "legacy_asset_records": report["assets"]["records"],
            "mapping_layer_visual_assets": mapping_count,
            "complete_visual_assets": complete_count,
            "complete_assets_schema_valid": complete.get("schema_valid_count", 0),
            "registered_sources": report["source_registry"]["registered_sources"],
            "target_10000": 10000,
            "remaining_to_10000": 10000 - complete_count,
        },
        "limitations": [
            "63 legacy records are not formal complete visual assets.",
            f"{complete_count} complete Asset v1 records are schema-valid upgrades from human-accepted mappings; enrichment is rule-derived and not independently human-reviewed.",
            f"10,000 target is unmet: {10000 - complete_count} complete visual assets remain; release remains PARTIAL.",
            "SQLite v2 marks legacy rows with is_formal=0 and stores mapping-layer rows separately from complete_assets.",
        ],
    }
    manifest_path = out / "DATA_MANIFEST.json"
    manifest_path.write_text(json.dumps(data_manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    data_entries.append((manifest_path, Path("DATA_MANIFEST.json")))
    _write_zip(data_zip, data_entries)

    info = {
        "product": "全域视觉资产研究与生成引擎",
        "release_status": "PARTIAL",
        "version": "1.0-development",
        "commit": commit,
        "generated_at": generated_at,
        "ci_run": ci_run,
        "artifact_id": artifact_id,
        "counts": {
            "legacy_asset_records": report["assets"]["records"],
            "formal_schema_valid_records": report["formal_asset_quality_gate"]["schema_valid_records"],
            "mapping_layer_visual_assets": mapping_count,
            "complete_visual_assets": complete_count,
            "complete_assets_schema_valid": complete.get("schema_valid_count", 0),
            "registered_sources": report["source_registry"]["registered_sources"],
            "research_source_references": report["source_registry"]["research_source_reference_count"],
            "dimensions": report["dimension_registry"]["dimension_count"],
            "target_10000": 10000,
            "remaining_to_10000": 10000 - complete_count,
        },
        "data_package": data_zip.name,
        "source_package": source_zip.name,
        "database": db_path.name,
        "test_evidence": "docs/TEST_REPORT.md",
        "acceptance": "PARTIAL; see docs/ACCEPTANCE_REPORT.md and docs/KNOWN_LIMITATIONS.md",
    }
    info_path = out / "RELEASE_INFO.json"
    info_path.write_text(json.dumps(info, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    entries = [source_zip, data_zip, db_path, manifest_path, info_path]
    lines = [f"{_sha256(path)}  {path.name}" for path in entries]
    checksums = out / "SHA256SUMS.txt"
    checksums.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for path in entries:
        verify_zip(path) if path.suffix == ".zip" else None
    return {
        "release_info": info,
        "artifacts": [{"path": str(path), "sha256": _sha256(path), "bytes": path.stat().st_size} for path in entries],
        "checksums": str(checksums),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--commit")
    parser.add_argument("--ci-run")
    parser.add_argument("--artifact-id")
    parser.add_argument("--include-untracked", action="store_true", help="local packaging of uncommitted new files")
    args = parser.parse_args()
    try:
        result = create_release(out_dir=args.out, commit=args.commit, ci_run=args.ci_run,
                                artifact_id=args.artifact_id, include_untracked=args.include_untracked)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
