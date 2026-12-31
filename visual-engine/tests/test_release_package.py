import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from release_package import _secret_scan, create_release, verify_zip


class ReleasePackageTests(unittest.TestCase):
    def test_create_release_from_current_worktree(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "dist"
            result = create_release(out_dir=out, commit="TEST-C0MMIT", ci_run="TEST-RUN",
                                    artifact_id="TEST-ART", include_untracked=True)
            names = {item["path"].rsplit("/", 1)[-1] for item in result["artifacts"]}
            for name in ("Visual_Engine_Development_PARTIAL-src.zip",
                         "Visual_Asset_Data_PARTIAL.zip", "visual-v2.sqlite",
                         "DATA_MANIFEST.json", "RELEASE_INFO.json"):
                self.assertIn(name, names)
            self.assertTrue(Path(result["checksums"]).exists())
            self.assertEqual(result["release_info"]["release_status"], "PARTIAL")
            counts = result["release_info"]["counts"]
            self.assertEqual(counts["legacy_asset_records"], 63)
            self.assertEqual(counts["formal_schema_valid_records"], 0)
            self.assertEqual(counts["mapping_layer_visual_assets"], 1000)
            self.assertEqual(counts["complete_visual_assets"], 1063)
            self.assertEqual(counts["complete_assets_schema_valid"], 1063)
            self.assertEqual(counts["registered_sources"], 12)
            self.assertEqual(counts["target_10000"], 10000)
            self.assertEqual(counts["remaining_to_10000"], 8937)
            source_names = verify_zip(out / "Visual_Engine_Development_PARTIAL-src.zip")
            data_names = verify_zip(out / "Visual_Asset_Data_PARTIAL.zip")
            self.assertTrue(any(name.endswith("visual_cli.py") for name in source_names))
            self.assertTrue(any(name.endswith("research/sources.json") for name in data_names))
            self.assertTrue(any(name.endswith("visual-v2.sqlite") for name in data_names))
            self.assertFalse(any("/build/" in name or "__pycache__" in name for name in source_names + data_names))
            manifest = json.loads((out / "DATA_MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["release_status"], "PARTIAL")
            self.assertEqual(manifest["counts"]["complete_visual_assets"], 1063)
            self.assertEqual(manifest["counts"]["remaining_to_10000"], 8937)
            self.assertTrue(manifest["files"])
            self.assertTrue(any(row["path"].endswith("complete-assets/visual_assets_v1.jsonl") for row in manifest["files"]))
            self.assertTrue(any(name.endswith("data/complete-assets/visual_assets_v1.jsonl") for name in data_names))
            sums = (out / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(sums), 5)

    def test_secret_scan_and_zip_guard_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.py"
            bad.write_text("token = 'ghp_" + "x" * 30 + "'", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "secret-like"):
                _secret_scan([(bad, Path("visual-engine/bad.py"))])
            archive = Path(tmp) / "bad.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("visual-engine/build/leak.txt", "x")
            with self.assertRaisesRegex(ValueError, "forbidden"):
                verify_zip(archive)


if __name__ == "__main__":
    unittest.main()
