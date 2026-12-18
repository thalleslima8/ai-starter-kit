"""Kit-only fixtures and checks for the interactive migration validation (B1).

Procedure: docs/epics/attachments/b1-interactive-validation.md

  python tests/interactive_b1.py prepare <empty folder outside the temp folder>
  python tests/interactive_b1.py verify <folder> <old|new>
  python tests/interactive_b1.py snapshot <folder> <old|new>
  python tests/interactive_b1.py unchanged <folder> <old|new>

The checks read files only. They do not show who approved an operation.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import migration_fixtures as fixtures

TARGET = {"old": "CLAUDE.md", "new": "AGENTS.md"}
RULE = "Run `make synthetic-test`."
COMMAND = ".claude/commands/spike.md"
SETTINGS = ".claude/settings.json"
MARKETPLACE = {"my-skills": {"source": {"source": "github", "repo": "thalleslima8/my-skills"}}}
# Harmless custom values that the migration must keep.
CUSTOM = {
    "permissions": {"deny": ["Read(./.env)"]},
    "env": {"APP_MODE": "synthetic"},
    "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo synthetic-hook"}]}]},
}


def prepare(work, allow_temporary=False):
    work = Path(work).resolve()
    if not allow_temporary and work.is_relative_to(Path(tempfile.gettempdir()).resolve()):
        raise ValueError("use a folder outside the temporary folder: CLAUDE.md may not load there")
    for layout in TARGET:
        project = work / layout
        fixtures.build(layout, project)
        (project / SETTINGS).write_text(json.dumps(CUSTOM, indent=2) + "\n", encoding="utf-8")
        for args in (["init", "-q"], ["-c", "core.autocrlf=false", "add", "-A"],
                     ["-c", "user.name=kit", "-c", "user.email=kit@example.invalid",
                      "commit", "-q", "-m", "fixture"]):
            subprocess.run(["git", "-C", str(project), *args], check=True, capture_output=True)
        save(work, layout, "before")


def save(work, layout, label):
    path = Path(work) / f"{layout}.{label}.json"
    path.write_text(json.dumps(fixtures.snapshot(Path(work) / layout), indent=2), encoding="utf-8")


def load(work, layout, label):
    return json.loads((Path(work) / f"{layout}.{label}.json").read_text(encoding="utf-8"))


def verify(work, layout):
    """Return the failed criteria of a migration that replaced the local command."""
    project, target = Path(work) / layout, TARGET[layout]
    before, after = load(work, layout, "before"), fixtures.snapshot(project)
    backup = {digest for name, digest in after.items() if name.startswith(".claude.bak-")}
    changed = {name for name in before if after.get(name) != before[name]}
    added = {name for name in after.keys() - before.keys() if not name.startswith(".claude.bak-")}
    original = subprocess.check_output(
        ["git", "-C", str(project), "show", f"HEAD:{target}"], encoding="utf-8").splitlines()
    text = (project / target).read_text(encoding="utf-8").splitlines()
    settings = json.loads((project / SETTINGS).read_text(encoding="utf-8-sig"))
    checks = {
        "the local command is removed": COMMAND not in after,
        "the rule is in the instruction file once": text.count(RULE) == 1,
        "existing instruction lines stay": all(line in text for line in original),
        "settings keep every custom value": all(settings.get(k) == v for k, v in CUSTOM.items()),
        "settings enable the plugin":
            settings.get("enabledPlugins", {}).get("workflow@my-skills") is True
            and "my-skills" in settings.get("extraKnownMarketplaces", {}),
        "each changed or removed file has an identical backup": all(before[n] in backup for n in changed),
        "unrelated files are unchanged": changed <= {COMMAND, SETTINGS, target} and not added,
    }
    return [name for name, passed in checks.items() if not passed]


def main(argv):
    if len(argv) == 2 and argv[0] == "prepare":
        prepare(argv[1])
        print("fixtures ready: " + ", ".join(TARGET))
        return 0
    if len(argv) != 3 or argv[0] not in ("verify", "snapshot", "unchanged") or argv[2] not in TARGET:
        print(__doc__)
        return 2
    action, work, layout = argv
    if action == "snapshot":
        save(work, layout, "after")
        return 0
    if action == "verify":
        failed = verify(work, layout)
    else:
        changes = fixtures.changes(load(work, layout, "after"), Path(work) / layout)
        failed = [f"{kind}: {names}" for kind, names in changes.items() if names]
    print("PASS" if not failed else "FAIL: " + "; ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
