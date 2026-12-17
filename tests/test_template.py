"""Kit-only checks: copy method, local links and instruction preservation."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import acceptance_release as acceptance
import migration_fixtures as fixtures

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
KIT_COPY = re.compile(r"/tmp/ai-base/([^\s]+)")
# Baseline lines replaced by the strict MUST policy (DA-003, DA-004).
REPLACED = {
    "> A **única** exceção é uma instrução **explícita do usuário** para desviar de",
    "> uma regra.",
    "2. **Regras DEVE são inegociáveis** sem autorização explícita do usuário.",
    "4. **Se o pedido do usuário conflitar com uma regra**, não desvie em silêncio:",
    "   aponte o ID da regra (ex.: `API-030`) e o impacto, e só prossiga com",
    "   confirmação. Ao prosseguir, registre a exceção como `DA-###` no épico",
    "   correspondente, citando o ID da regra e a justificativa.",
}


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
        baseline = fixtures.baseline_claude()
        body = baseline[baseline.index("## Propósito do projeto"):]
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual([line for line in body.splitlines()
                          if line not in agents and line not in REPLACED], [])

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

    def test_no_wording_weakens_the_must_policy(self):
        def text(name):
            return " ".join((ROOT / name).read_text(encoding="utf-8").replace("\n>", " ").split())
        agents, standards = text("AGENTS.md"), text("docs/standards/README.md")
        for weak in ("é uma instrução **explícita do usuário**",
                     "sem autorização explícita do usuário", "impacto, e só prossiga com confirmação"):
            self.assertNotIn(weak, agents)
        self.assertNotIn("Descumprir exige uma decisão registrada", standards)
        self.assertIn("não autoriza o desvio", standards)
        for kept in ("Nenhum destes motivos autoriza desvio", "ficar mais simples",
                     "citando o ID da regra"):
            self.assertIn(kept, agents)

    def test_headings_used_by_v1_migration_are_in_agents(self):
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()
        claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
        for heading in ("## Convenções de código", "## Task management",
                        "## Convenções de commit",
                        "## Stack e camadas específicas do projeto"):
            self.assertIn(heading, agents)
            self.assertNotIn(heading, claude)

    def test_new_project_without_kit_files_has_no_kit_ci_or_broken_link(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        block = readme.split("### Projeto novo em outra stack")[1].split("```")[1]
        line = next(line for line in block.splitlines() if line.startswith("rm -rf docs"))
        removed = line.split("#")[0].split()[2:]
        tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            for name in tracked.splitlines():
                if name == "README.md" or any(
                        name == item or name.startswith(item + "/") for item in removed):
                    continue  # README.md is replaced by the project's own
                target = project / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / name, target)
            self.assertEqual(list(project.glob(".github/workflows/*")), [])
            self.assertEqual(broken_links(project), [])

    def test_template_ships_no_generated_framework_file(self):
        tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, encoding="utf-8")
        generated = re.compile(r"(^|/)\.ai-dev/|^\.claude/(agents|skills)/v2-|(config|lock)\.schema\.json$")
        self.assertEqual([name for name in tracked.splitlines() if generated.search(name)], [])

    def test_onboarding_pins_the_stable_release(self):
        guide = (ROOT / "docs/ai-dev-v2.md").read_text(encoding="utf-8")
        for value in (acceptance.STABLE, *acceptance.PINS[acceptance.STABLE].values()):
            self.assertIn(value, guide)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("rc.1", readme)
        self.assertNotIn("(draft)", readme)
        workflow = (ROOT / ".github/workflows/template-checks.yml").read_text(encoding="utf-8")
        self.assertIn("my-skills@" + acceptance.PINS[acceptance.STABLE]["commit"], workflow)


class MigrationFixtureTest(unittest.TestCase):
    def test_layouts_have_the_expected_instruction_files(self):
        expected = {
            "old": (True, False, False), "new": (True, True, True),
            "agents-only": (False, True, False), "no-import": (True, True, False),
            "missing-agents": (True, False, True),
        }
        self.assertEqual(sorted(expected), sorted(fixtures.SUPPORTED + fixtures.CONFLICTS))
        for layout, shape in expected.items():
            with self.subTest(layout=layout), tempfile.TemporaryDirectory() as temp:
                fixtures.build(layout, temp)
                claude = Path(temp, "CLAUDE.md")
                lines = claude.read_text(encoding="utf-8").splitlines() if claude.exists() else []
                self.assertEqual(
                    (claude.exists(), Path(temp, "AGENTS.md").exists(), "@AGENTS.md" in lines),
                    shape)
                self.assertTrue(set(fixtures.USER_FILES) <= set(fixtures.snapshot(temp)))

    def test_changes_reports_every_kind_of_write(self):
        with tempfile.TemporaryDirectory() as temp:
            fixtures.build("old", temp)
            before = fixtures.snapshot(temp)
            self.assertEqual(fixtures.changes(before, temp),
                             {"added": [], "removed": [], "modified": []})
            Path(temp, "extra.txt").write_text("x", encoding="utf-8")
            Path(temp, "README.md").write_text("x", encoding="utf-8")
            Path(temp, ".flow/state.json").unlink()
            self.assertEqual(fixtures.changes(before, temp), {
                "added": ["extra.txt"], "removed": [".flow/state.json"],
                "modified": ["README.md"]})

    def test_build_refuses_a_non_empty_destination(self):
        with tempfile.TemporaryDirectory() as temp:
            Path(temp, "user.txt").write_text("x", encoding="utf-8")
            with self.assertRaises(ValueError):
                fixtures.build("new", temp)
            self.assertEqual(list(fixtures.snapshot(temp)), ["user.txt"])


if __name__ == "__main__":
    unittest.main()
