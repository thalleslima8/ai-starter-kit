"""Kit-only checks: copy method, local links and instruction preservation."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import acceptance_release as acceptance
import interactive_b1 as b1
import migration_fixtures as fixtures
import procedures

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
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


class TemplateTest(unittest.TestCase):
    def test_kit_links_resolve(self):
        self.assertEqual(broken_links(ROOT), [])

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


class CopyProcedureTest(unittest.TestCase):
    """Run the copy block of README.md in bash, as a person does."""

    TARGETS = ("AGENTS.md", "CLAUDE.md", ".claude/settings.json",
               "docs/standards/README.md", "docs/ai-dev-v2.md")
    NOTHING = {"added": [], "removed": [], "modified": []}

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.kit = procedures.kit_copy(ROOT, Path(temp.name, "kit"))
        self.project = Path(temp.name, "product")
        for name in ("docs/README.md", "docs/epics/backlog/.gitkeep",
                     ".github/workflows/ci.yml", "src/app.cs"):
            self.write(name, "product file\n")

    def write(self, name, text):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def copy_kit(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        block = procedures.bash_blocks(readme, "### Projeto novo usando limaj-framework")[1]
        return procedures.run_block(block, self.project, {"/tmp/ai-base": self.kit.as_posix()})

    def assert_no_nesting(self):
        for name in (".claude/.claude", "docs/standards/standards", "docs/docs"):
            self.assertFalse((self.project / name).exists(), name)

    def test_copy_adds_only_kit_files_and_imports_resolve(self):
        before = fixtures.snapshot(self.project)
        self.copy_kit()
        changed = fixtures.changes(before, self.project)
        self.assertEqual((changed["modified"], changed["removed"]), ([], []))
        for name in self.TARGETS:
            self.assertEqual((self.project / name).read_bytes(), (self.kit / name).read_bytes(), name)
        self.assertEqual(procedures.broken_imports(self.project), [])
        self.assertEqual(broken_links(self.project), [])
        self.assertFalse((self.project / ".github/workflows/template-checks.yml").exists())
        self.assert_no_nesting()

    def test_an_existing_target_stops_the_whole_copy(self):
        for name in ("AGENTS.md", "CLAUDE.md", ".claude/settings.json",
                     "docs/standards/general.md", "docs/ai-dev-v2.md"):
            with self.subTest(existing=name):
                self.write(name, "project-owned\n")
                before = fixtures.snapshot(self.project)
                self.assertIn("Nothing was copied", self.copy_kit())
                self.assertEqual(fixtures.changes(before, self.project), self.NOTHING)
                (self.project / name).unlink()
                if name == "docs/standards/general.md":
                    (self.project / "docs/standards").rmdir()

    def test_existing_claude_directory_is_merged_not_nested(self):
        self.write(".claude/commands/spike.md", "local command\n")
        before = fixtures.snapshot(self.project)
        self.copy_kit()
        changed = fixtures.changes(before, self.project)
        self.assertEqual((changed["modified"], changed["removed"]), ([], []))
        self.assertTrue((self.project / ".claude/settings.json").is_file())
        self.assert_no_nesting()

    def test_a_second_run_changes_nothing(self):
        self.copy_kit()
        before = fixtures.snapshot(self.project)
        self.copy_kit()
        self.assertEqual(fixtures.changes(before, self.project), self.NOTHING)
        self.assert_no_nesting()

    def test_broken_import_is_detected(self):
        self.copy_kit()
        (self.project / "AGENTS.md").unlink()
        self.assertEqual(procedures.broken_imports(self.project), ["AGENTS.md"])


class InteractiveValidationTest(unittest.TestCase):
    """SIMULATED migration: it checks the verifier, not the skill."""

    def simulate(self, work, layout):
        project = work / layout
        target = b1.TARGET[layout]
        backup = project / ".claude.bak-2026-01-01"
        for name in (target, ".claude/settings.json", ".claude/commands/spike.md"):
            copy = backup / name
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(project / name, copy)
        with (project / target).open("a", encoding="utf-8", newline="\n") as stream:
            stream.write("\n### Testes\n\n" + b1.RULE + "\n")
        settings = project / ".claude/settings.json"
        merged = json.loads(settings.read_text(encoding="utf-8"))
        merged["enabledPlugins"] = {"workflow@my-skills": True}
        merged["extraKnownMarketplaces"] = b1.MARKETPLACE
        settings.write_text(json.dumps(merged), encoding="utf-8")
        (project / ".claude/commands/spike.md").unlink()
        return project

    def test_verifier_accepts_a_complete_migration_and_rejects_damage(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            work = Path(temp)
            b1.prepare(work, allow_temporary=True)
            for layout in fixtures.SUPPORTED:
                with self.subTest(layout=layout):
                    self.assertNotEqual(b1.verify(work, layout), [])
                    project = self.simulate(work, layout)
                    self.assertEqual(b1.verify(work, layout), [])
                    (project / "README.md").write_text("changed", encoding="utf-8")
                    self.assertIn("unrelated files are unchanged", b1.verify(work, layout))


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
