"""Kit-only checks: copy method, local links and instruction preservation."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "50f7ce8"  # last revision with the instructions inside CLAUDE.md
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
KIT_COPY = re.compile(r"/tmp/ai-base/([^\s]+)")


def broken_links(root):
    broken = []
    for page in root.rglob("*.md"):
        if ".git" in page.parts:
            continue
        for target in LINK.findall(page.read_text(encoding="utf-8")):
            path = target.split("#")[0]
            if path and "://" not in path and not (page.parent / path).exists():
                broken.append(f"{page.relative_to(root).as_posix()} -> {target}")
    return broken


def documented_copies():
    """Sources that the limaj copy method in README.md takes from the kit."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    block = readme.split("### Projeto novo usando limaj-framework")[1].split("```")[1]
    commands = [line for line in block.splitlines() if line.startswith(("cp ", "mkdir "))]
    return [path for line in commands for path in KIT_COPY.findall(line)]


class TemplateTest(unittest.TestCase):
    def test_kit_links_resolve(self):
        self.assertEqual(broken_links(ROOT), [])

    def test_documented_copy_method_leaves_no_broken_link(self):
        copies = documented_copies()
        self.assertIn("AGENTS.md", copies)
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            for relative in copies:
                source, target = ROOT / relative, project / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                if source.is_dir():
                    shutil.copytree(source, target)
                else:
                    shutil.copy(source, target)
            self.assertEqual(broken_links(project), [])

    def test_claude_layer_imports_agents(self):
        lines = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
        self.assertIn("@AGENTS.md", lines)

    def test_baseline_instructions_are_preserved(self):
        baseline = subprocess.check_output(
            ["git", "show", f"{BASELINE}:CLAUDE.md"], cwd=ROOT, encoding="utf-8")
        body = baseline[baseline.index("## Propósito do projeto"):]
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual([line for line in body.splitlines() if line not in agents], [])

    def test_consolidated_obligations_remain(self):
        agents = " ".join((ROOT / "AGENTS.md").read_text(encoding="utf-8").split())
        for phrase in (
            "supported runtimes", "testable acceptance criteria",
            "critical findings also block", "synthetic test data", "raw transcripts",
            "in English", "ASD-STE100", "merge outside the agent", "explicit, verified human approval",
            "authorized scope", "agent consensus alone is not authorization",
            "cite o ID da regra", "docs/standards/README.md",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, agents)


if __name__ == "__main__":
    unittest.main()
