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
        baseline = subprocess.check_output(
            ["git", "show", f"{BASELINE}:CLAUDE.md"], cwd=ROOT, encoding="utf-8")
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


if __name__ == "__main__":
    unittest.main()
