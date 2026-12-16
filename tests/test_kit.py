import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CS = ROOT / "templates" / "creator-studio" / "scripts"


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class CleanCutsTests(unittest.TestCase):
    def setUp(self):
        self.m = load(CS / "clean_cuts.py")

    def test_fillers_and_repeats(self):
        with tempfile.TemporaryDirectory() as d:
            tp = Path(d) / "t.json"
            tp.write_text(json.dumps({"segments": [
                {"start": 0, "end": 2, "text": "hola a todos bienvenidos", "words": [
                    {"word": "hola", "start": 0.0, "end": 0.4}, {"word": "eh", "start": 0.5, "end": 0.8}]},
                {"start": 2, "end": 4, "text": "hola a todos bienvenidos", "words": []},
            ]}))
            f = self.m.find_filler_cuts(self.m.load_words(tp), ["es"])
            r = self.m.find_repeat_cuts(tp)
            self.assertEqual(len(f), 1)
            self.assertEqual(len(r), 1)

    def test_subtract_cuts(self):
        out = self.m.subtract_cuts([{"start": 0.0, "end": 10.0}], [{"start": 4.0, "end": 5.0}])
        self.assertEqual(out, [{"start": 0.0, "end": 4.0}, {"start": 5.0, "end": 10.0}])


class FcpxmlTests(unittest.TestCase):
    def test_overlay_nested_and_parseable(self):
        m = load(CS / "export_fcpxml.py")
        plan = {"source": "/tmp/a.mp4", "meta": {"width": 1920, "height": 1080, "duration": 20.0},
                "keep_segments": [{"start": 0, "end": 5}, {"start": 8, "end": 15}]}
        xml = m.build_xml(plan, [{"path": "/tmp/g.mov", "start": 6.0, "duration": 2}])
        root = ET.fromstring(xml.split("\n", 2)[2])
        spine = root.find(".//spine")
        for c in spine:
            self.assertNotIn("lane", c.attrib)
        self.assertEqual(len(spine.findall(".//asset-clip[@lane='1']")), 1)


class DocsGraphTests(unittest.TestCase):
    def test_generates_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "api").mkdir()
            (p / "api" / "main.go").write_text("package main\n")
            subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_docs_graph.py"), d], check=True)
            ET.parse(p / "docs" / "architecture.graphml")
            self.assertTrue((p / "docs" / "wiki" / "INDEX.md").exists())
            self.assertTrue((p / "docs" / "obsidian" / "mod-api.md").exists())


class SyncTests(unittest.TestCase):
    def test_dry_run(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_configs.py"), "--dry-run"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


class ApplyBaseTests(unittest.TestCase):
    def test_single_project(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            subprocess.run(["git", "init", "-q", d], check=True)
            (p / "go.mod").write_text("module x\n")
            subprocess.run([sys.executable, str(ROOT / "scripts" / "apply_project_base.py"), "--single", d], check=True)
            for f in ("AGENTS.md", "GEMINI.md", "TASKS.md", "opencode.json", ".agents/tools/generate_docs_graph.py"):
                self.assertTrue((p / f).exists(), f)
            self.assertIn("Reglas comunes", (p / "AGENTS.md").read_text())


if __name__ == "__main__":
    unittest.main()
