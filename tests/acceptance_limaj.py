"""Kit-only check of the limaj-framework adoption procedure on a disposable copy.

Needs network access to clone the public repository at one commit. Writes only
to a temporary directory; the Limaj repository is never changed.

Usage: python tests/acceptance_limaj.py -v
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import migration_fixtures as fixtures
import procedures

ROOT = Path(__file__).resolve().parents[1]
LIMAJ = "https://github.com/limajsolutions/limaj-framework"
COMMIT = "270af36c352fea9dd0e5ba266d9daa14f163eeeb"
PATCH = ROOT / "docs/epics/attachments/limaj-framework-adoption.patch"
NOTHING = {"added": [], "removed": [], "modified": []}


def git(folder, *args):
    subprocess.run(["git", "-C", str(folder), "-c", "core.autocrlf=false", *args],
                   check=True, capture_output=True)


class LimajAdoptionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.work = Path(cls.temp.name)
        cls.current = cls.work / "limaj-current"
        cls.current.mkdir()
        git(cls.current, "init", "-q")
        git(cls.current, "fetch", "-q", "--depth", "1", LIMAJ, COMMIT)
        git(cls.current, "checkout", "-q", "FETCH_HEAD")
        cls.patched = cls.work / "limaj-patched"
        shutil.copytree(cls.current, cls.patched)
        git(cls.patched, "apply", str(PATCH))

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def product(self, name, limaj):
        """Steps 1 and 2 of the Limaj README, then a clone of this kit beside the product."""
        base = self.work / name
        product = base / "Acme"
        shutil.copytree(limaj / "template-backend", product)
        readme = (limaj / "README.md").read_text(encoding="utf-8")
        procedures.run_block(procedures.bash_blocks(readme, "### 2.")[0], product)
        procedures.kit_copy(ROOT, base / "ai-starter-kit")
        return product

    def adopt(self, product, limaj):
        readme = (limaj / "README.md").read_text(encoding="utf-8")
        return procedures.run_block(procedures.bash_blocks(readme, "### 6.")[0], product)

    def test_current_procedure_leaves_a_broken_import(self):
        product = self.product("current", self.current)
        self.adopt(product, self.current)
        self.assertEqual(procedures.broken_imports(product), ["AGENTS.md"])
        self.assertFalse((product / "docs/standards").exists())

    def test_patched_procedure_adds_only_kit_files(self):
        product = self.product("patched", self.patched)
        before = fixtures.snapshot(product)
        self.adopt(product, self.patched)
        changed = fixtures.changes(before, product)
        self.assertEqual((changed["modified"], changed["removed"]), ([], []))
        self.assertEqual(
            [n for n in changed["added"] if not n.startswith("docs/standards/")],
            [".claude/settings.json", "AGENTS.md", "CLAUDE.md", "docs/ai-dev-v2.md"])
        self.assertIn("docs/standards/general.md", changed["added"])
        self.assertEqual(procedures.broken_imports(product), [])

        again = fixtures.snapshot(product)
        self.assertIn("Nothing was copied", self.adopt(product, self.patched))
        self.assertEqual(fixtures.changes(again, product), NOTHING)

    def test_patched_procedure_keeps_existing_instructions(self):
        product = self.product("existing", self.patched)
        (product / "CLAUDE.md").write_text("project-owned\n", encoding="utf-8")
        before = fixtures.snapshot(product)
        self.assertIn("Already exists: CLAUDE.md", self.adopt(product, self.patched))
        self.assertEqual(fixtures.changes(before, product), NOTHING)


if __name__ == "__main__":
    unittest.main()
