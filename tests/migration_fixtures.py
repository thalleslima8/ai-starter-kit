"""Kit-only synthetic projects for migration acceptance (B1 and E15).

Usage: python tests/migration_fixtures.py <layout> <empty directory>
"""
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "50f7ce8"  # last revision with the instructions inside CLAUDE.md
# Layouts a migration accepts, then layouts where it must stop without changes.
SUPPORTED = ("old", "new")
CONFLICTS = ("agents-only", "no-import", "missing-agents")

USER_SECTION = "\n## User section\n\nKeep this synthetic rule. Read the token from `${APP_TOKEN}`.\n"
USER_FILES = {
    ".claude/commands/spike.md": "# Local command\n\nRun `make synthetic-test`.\n",
    ".claude/settings.local.json": '{"permissions": {"allow": []}}\n',
    ".flow/state.json": '{"run": "synthetic", "step": 1}\n',
    "docs/epics/backlog/user-epic.md": "# User epic\n",
    "README.md": "# Synthetic project\n",
}


def baseline_claude():
    return subprocess.check_output(
        ["git", "show", f"{BASELINE}:CLAUDE.md"], cwd=ROOT, encoding="utf-8")


def instruction_files(layout):
    def current(name):
        return (ROOT / name).read_text(encoding="utf-8")

    if layout == "old":
        return {"CLAUDE.md": baseline_claude() + USER_SECTION}
    split = {"CLAUDE.md": current("CLAUDE.md"), "AGENTS.md": current("AGENTS.md") + USER_SECTION}
    if layout == "new":
        return split
    if layout == "agents-only":
        return {"AGENTS.md": split["AGENTS.md"]}
    if layout == "no-import":
        return {"CLAUDE.md": baseline_claude(), "AGENTS.md": split["AGENTS.md"]}
    if layout == "missing-agents":
        return {"CLAUDE.md": split["CLAUDE.md"]}
    raise ValueError(f"unknown layout: {layout}")


def build(layout, dest):
    files = {**USER_FILES, **instruction_files(layout)}
    dest = Path(dest)
    if dest.exists() and any(dest.iterdir()):
        raise ValueError(f"destination is not empty: {dest}")
    for name, text in files.items():
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def snapshot(root):
    root = Path(root)
    return {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(root).parts}


def changes(before, root):
    """Compare a snapshot with the current files. All empty means no write."""
    after = snapshot(root)
    return {
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "modified": sorted(name for name in before.keys() & after.keys()
                           if before[name] != after[name]),
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    build(sys.argv[1], sys.argv[2])
