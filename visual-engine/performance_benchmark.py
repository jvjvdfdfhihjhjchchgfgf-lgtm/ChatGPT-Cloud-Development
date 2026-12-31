"""Synthetic scale benchmarks for SQLite v2 (clearly synthetic, not research assets).

Generates synthetic rows only; records query and import latency for 10k/100k
scale. Results are labeled synthetic; they do not claim real-world performance.
"""
import argparse
import json
import tempfile
import time
from pathlib import Path

from database_v2 import build, search, search_complete_assets, stats


def _synthetic_rows(prefix, count, domain="天体物理"):
    return [{
        "asset_id": f"{prefix}{index:06d}",
        "name": f"合成条目 {index}",
        "domain": domain,
        "category": "合成基准",
        "source_type": "synthetic",
        "visual_features": [f"特征{index}", "弧形光带"],
        "creative_applications": ["海报"],
        "definition": "合成基准数据，不代表研究资产。",
    } for index in range(count)]


def _bench_query(path, label, count):
    started = time.perf_counter()
    result = search(path, "合成条目", limit=count)
    elapsed = time.perf_counter() - started
    return {"label": label, "rows_scanned_estimate": result["count"], "elapsed_seconds": round(elapsed, 4)}


def run(root=Path(__file__).resolve().parent, scales=(10_000, 100_000)):
    results = {"schema_version": 1, "mode": "synthetic_scale_benchmark", "synthetic": True}
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        work = base / "project"
        work.mkdir()
        (work / "assets").symlink_to(root / "assets", target_is_directory=True)
        research_link = work / "research"
        research_link.symlink_to(root / "research", target_is_directory=True)
        data_dir = work / "data" / "cku-public"
        data_dir.mkdir(parents=True)
        for name in ("visual_assets.jsonl", "visual_batch_decisions.jsonl"):
            source = root / "data" / "cku-public" / name
            if source.exists():
                (data_dir / name).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        complete_dir = work / "data" / "complete-assets"
        complete_dir.mkdir(parents=True)
        complete_source = root / "data" / "complete-assets" / "visual_assets_v1.jsonl"
        if complete_source.exists():
            (complete_dir / "visual_assets_v1.jsonl").write_text(complete_source.read_text(encoding="utf-8"), encoding="utf-8")
        for scale in scales:
            path = base / f"bench-{scale}.sqlite"
            synthetic_assets = work / "assets_synthetic"
            synthetic_assets.mkdir(exist_ok=True)
            (synthetic_assets / "seed.json").write_text(json.dumps(_synthetic_rows("SYN", scale)), encoding="utf-8")
            original = work / "assets"
            if original.is_symlink() or original.exists():
                original.unlink()
            original.symlink_to(synthetic_assets, target_is_directory=True)
            started = time.perf_counter()
            build(work, path=path)
            build_seconds = time.perf_counter() - started
            results[f"import_{scale}"] = {
                "rows": scale, "build_seconds": round(build_seconds, 3),
                "notice": "Synthetic rows built into SQLite v2; not research assets.",
            }
            results[f"query_{scale}"] = _bench_query(path, f"substring query at {scale}", 50)
            stats_result = stats(path)
            results[f"stats_{scale}"] = {"assets": stats_result["counts"]["assets"]}
            original.unlink()
            original.symlink_to(root / "assets", target_is_directory=True)
    results["notice"] = "Synthetic benchmark only; no research, approval or real-world latency claims."
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write the benchmark report to a JSON file")
    args = parser.parse_args(argv)
    result = run()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
