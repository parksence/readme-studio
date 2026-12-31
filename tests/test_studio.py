"""Unit tests for readme-studio auditor and SVG/launch-kit generators."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import studio  # noqa: E402


class TestReadmeStudio(unittest.TestCase):
    def test_audit_flags_slop_and_missing_visuals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "README.md").write_text("# demo\n\nA revolutionary tool that seamlessly supercharges everything.\n")
            res = studio.audit_repo(p)
            self.assertLess(res["score"], 40)
            self.assertIn("revolutionary", res["slop_hits"])
            self.assertIn("seamlessly", res["slop_hits"])

    def test_audit_passes_clean_visual_readme(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "LICENSE").write_text("MIT")
            (p / ".github" / "workflows").mkdir(parents=True)
            (p / "README.md").write_text(
                '<p><img src="assets/hero.svg" width="100%"></p>\n'
                '<p><a href="README.ko.md">Korean</a></p>\n'
                '<p><img src="https://img.shields.io/badge/license-MIT-111"></p>\n\n'
                "Fast local failover proxy with zero dependencies.\n\n"
                "```bash\npip install demo\n```\n\n"
                "| Feature | Tool |\n|---|---|\n| Failover | Yes |\n"
            )
            res = studio.audit_repo(p)
            self.assertEqual(res["score"], 100)
            self.assertEqual(res["slop_hits"], [])
            self.assertEqual(res["privacy_leaks"], [])

    def test_svg_and_launch_kit_generation(self) -> None:
        svg = studio.generate_terminal_demo_svg("demo", [("cmd", "demo run"), ("ok", "done")])
        self.assertIn("<svg", svg)
        self.assertIn("@keyframes", svg)

        ba = studio.generate_before_after_svg("lan-llm", 35, 100, "Turn plain READMEs into visual pages")
        self.assertIn("BEFORE · 35/100", ba)
        self.assertIn("AFTER · 100/100", ba)


if __name__ == "__main__":
    unittest.main()
