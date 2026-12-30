import gzip
import json
from pathlib import Path
import tempfile
import unittest

from cku_import import build_public_db, import_cku, search, stats


def make_fixture(root):
    (root / "03_source_registry").mkdir(parents=True)
    (root / "02_taxonomy").mkdir()
    (root / "06_knowledge_assets").mkdir()
    (root / "07_knowledge_graph").mkdir()
    (root / "08_visual_semantics").mkdir()
    sources = {"sources": [
        {"source_id": "S01", "source_name": "TermOnline", "source_url": "https://example.org/s01",
         "license": "noncommercial research only", "attribution_requirement": "cite S01"},
        {"source_id": "S02", "source_name": "MeSH", "source_url": "https://example.org/s02",
         "license": "public domain", "attribution_requirement": "NLM"},
        {"source_id": "S03", "source_name": "Gene Ontology", "source_url": "https://example.org/s03",
         "license": "CC BY 4.0", "attribution_requirement": "GO Consortium"},
        {"source_id": "S04", "source_name": "PubChem", "source_url": "https://example.org/s04",
         "license": "public domain", "attribution_requirement": "PubChem"},
        {"source_id": "S05", "source_name": "GBIF", "source_url": "https://example.org/s05",
         "license": "CC BY 4.0", "attribution_requirement": "GBIF"},
    ]}
    (root / "03_source_registry" / "sources.json").write_text(json.dumps(sources), encoding="utf-8")
    taxonomy = {"domains": [
        {"id": "04", "level": 1, "name": "生物与生命科学", "name_en": "Biology", "path": ["04 生物与生命科学"], "children": []},
        {"id": "03", "level": 1, "name": "化学与分子科学", "name_en": "Chemistry", "path": ["03 化学与分子科学"], "children": []},
    ]}
    (root / "02_taxonomy" / "taxonomy.json").write_text(json.dumps(taxonomy), encoding="utf-8")
    assets = [
        {"asset_id": "CKU-BIO-000001", "canonical_name_zh": "细菌", "canonical_name_en": "Bacteria",
         "asset_type": "TERM", "primary_domain": "04", "definition_zh": "", "definition_en": "A domain of life.",
         "source_ids": ["S02"], "source_license": ["S02:public_domain"], "verification_status": "SOURCE_LINKED",
         "confidence_level": 0.8, "language": "en", "visual_mappings": []},
        {"asset_id": "CKU-BIO-000002", "canonical_name_zh": "细胞分裂", "canonical_name_en": "cell division",
         "asset_type": "TERM", "primary_domain": "04", "definition_zh": "细胞繁殖过程。", "definition_en": "",
         "source_ids": ["S03"], "source_license": ["S03:CC_BY_4.0"], "verification_status": "SOURCE_LINKED",
         "confidence_level": 0.8, "language": "bilingual", "visual_mappings": []},
        {"asset_id": "CKU-CHM-000001", "canonical_name_zh": "咖啡因", "canonical_name_en": "Caffeine",
         "asset_type": "MATERIAL", "primary_domain": "03", "definition_zh": "", "definition_en": "A stimulant.",
         "source_ids": ["S04"], "source_license": ["S04:public_domain"], "verification_status": "SOURCE_LINKED",
         "confidence_level": 0.8, "language": "en", "visual_mappings": []},
        {"asset_id": "CKU-BIO-000003", "canonical_name_zh": "釉", "canonical_name_en": "Glaze",
         "asset_type": "TERM", "primary_domain": "04", "definition_zh": "受限来源定义。", "definition_en": "",
         "source_ids": ["S01"], "source_license": ["S01:noncommercial_research_only_with_attribution"],
         "verification_status": "SOURCE_LINKED", "confidence_level": 0.8, "language": "bilingual", "visual_mappings": []},
    ]
    with (root / "06_knowledge_assets" / "all_assets.jsonl").open("w", encoding="utf-8") as stream:
        for asset in assets:
            stream.write(json.dumps(asset, ensure_ascii=False) + "\n")
    relations = [
        {"relation_id": "REL-1", "source_asset_id": "CKU-BIO-000002", "target_asset_id": "CKU-BIO-000001",
         "relation_type": "RELATED_TO", "relation_class": "structural_lexical", "verification_status": "CANDIDATE"},
        {"relation_id": "REL-2", "source_asset_id": "CKU-BIO-000003", "target_asset_id": "CKU-BIO-000001",
         "relation_type": "RELATED_TO", "relation_class": "structural_lexical", "verification_status": "CANDIDATE"},
    ]
    with (root / "07_knowledge_graph" / "relations.jsonl").open("w", encoding="utf-8") as stream:
        for relation in relations:
            stream.write(json.dumps(relation, ensure_ascii=False) + "\n")
    mapping = {"mapping_id": "VM-1", "source_asset_id": "CKU-BIO-000003", "short_label": "釉面", "payload": {}}
    (root / "08_visual_semantics" / "visual_mappings.jsonl").write_text(
        json.dumps(mapping, ensure_ascii=False) + "\n", encoding="utf-8")


class CkuImportTests(unittest.TestCase):
    def test_public_mode_excludes_restricted_and_exports_gzip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cku = root / "cku"
            make_fixture(cku)
            db = root / "public.sqlite"
            out = root / "public"
            result = import_cku(cku, db, out, mode="public")
            self.assertEqual(result["assets"], 3)
            self.assertEqual(result["restricted_excluded_or_indexed"], 1)
            self.assertEqual(result["visual_mappings"], 0)
            self.assertEqual(result["relations"], 1)
            manifest = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["asset_count"], 3)
            self.assertEqual(manifest["source_ids"], ["S02", "S03", "S04", "S05"])
            self.assertTrue((out / "LICENSES.md").exists())
            with gzip.open(out / "knowledge_assets.public.jsonl.gz", "rt", encoding="utf-8") as stream:
                exported = [json.loads(line) for line in stream]
            self.assertEqual(len(exported), 3)
            self.assertNotIn("CKU-BIO-000003", {item["asset_id"] for item in exported})
            self.assertFalse(any("S01" in item["source_ids"] for item in exported))
            rebuilt = root / "rebuilt.sqlite"
            result = build_public_db(out, rebuilt)
            self.assertEqual(result["assets"], 3)
            self.assertEqual(result["relations"], 1)
            self.assertEqual(stats(rebuilt)["restricted_assets"], 0)
            self.assertEqual(search(rebuilt, "细菌")["count"], 1)

    def test_public_and_private_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cku = root / "cku"
            make_fixture(cku)
            public_db = root / "public.sqlite"
            private_db = root / "private.sqlite"
            import_cku(cku, public_db, mode="public")
            import_cku(cku, private_db, mode="private")
            public = search(public_db, "细菌")
            self.assertEqual(public["count"], 1)
            private = search(private_db, "受限", public_only=False)
            self.assertEqual(private["count"], 1)
            self.assertEqual(private["matched_by"], "substring_fallback")
            self.assertEqual(stats(public_db)["public_assets"], 3)
            self.assertEqual(stats(private_db)["restricted_assets"], 1)

    def test_invalid_inputs_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                import_cku(Path(tmp) / "missing", Path(tmp) / "x.sqlite")
            with self.assertRaises(ValueError):
                search(Path(tmp) / "missing.sqlite", "")
            with self.assertRaises(ValueError):
                search(Path(tmp) / "missing.sqlite", "x", limit=0)


if __name__ == "__main__":
    unittest.main()
