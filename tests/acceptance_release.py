"""Kit-only integration acceptance against the real my-skills release.

Needs `ai-dev` 2.0.0 on PATH and network access for HTTPS acquisition. No model
runs. Every write goes to a temporary directory, AI_DEV_HOME included.

Usage: python tests/acceptance_release.py -v
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import migration_fixtures as fixtures

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://github.com/thalleslima8/my-skills"
# Independent record: the maintainer's release identity, plus the content digest
# computed from the Git blobs of that commit.
PINS = {
    "2.0.0": {"commit": "00c294086c5c4eb9d7b27e21fcc6e68bb0620930",
              "content_sha256": "aec1bec71d58c5a17616fe5548ffb3cccf42c280b97a76f11f34e11ec0d80e99"},
    "2.0.0-rc.1": {"commit": "42075c91d9136f05606bbf2b0f77dba0fcb2c2e8",
                   "content_sha256": "f755a89bd846ae4a9b84a942b1093c03d3e887711dcc13962a149b0a51e4083b"},
}
STABLE, CANDIDATE = "2.0.0", "2.0.0-rc.1"
# Git rewrites the source to a host that cannot resolve: the network is unavailable.
OFFLINE = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_VALUE_0": "https://github.com/",
           "GIT_CONFIG_KEY_0": "url.https://offline.example.invalid/.insteadOf"}
NOTHING = {"added": [], "removed": [], "modified": []}
TEST_COMMAND = {"argv": ["python", "-m", "unittest"]}


def git(folder, *args):
    subprocess.run(["git", "-C", str(folder), "-c", "user.name=kit",
                    "-c", "user.email=kit@example.invalid", *args], check=True, capture_output=True)


def text_files(folder):
    """Snapshot without the CLI's own rollback record."""
    return {name: digest for name, digest in fixtures.snapshot(folder).items()
            if name != ".ai-dev/rollback.json"}


def new_project(dest):
    """Apply the README method for a new project in another stack."""
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, encoding="utf-8").splitlines()
    removed = ("docs/epics/", "tests/", "CHANGELOG.md", "README.md",
               ".github/workflows/template-checks.yml")
    for name in tracked:
        if not name.startswith(removed):
            target = dest / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, target)
    (dest / "README.md").write_text("# Synthetic product\n", encoding="utf-8")


class ReleaseAcceptanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cli = shutil.which("ai-dev")
        if not cls.cli:
            raise RuntimeError("ai-dev is not on PATH")
        cls.temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.work = Path(cls.temp.name)
        cls.home = cls.make_home("home")
        for version in PINS:
            cls.trust(cls.home, version)
        cls.fetched = {v: cls.run_cli(cls.home, "fetch", v, "--source", SOURCE) for v in PINS}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    @classmethod
    def make_home(cls, name):
        home = cls.work / name
        home.mkdir()
        (home / "sources.json").write_text(json.dumps({"sources": [SOURCE]}), encoding="utf-8")
        return home

    @staticmethod
    def trust(home, version, pin=None):
        path = home / "trust.json"
        pins = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        pins[f"{SOURCE} {version}"] = pin or PINS[version]
        path.write_text(json.dumps(pins), encoding="utf-8")

    @classmethod
    def run_cli(cls, home, *args, code=0, env=None):
        run = subprocess.run([cls.cli, *args], capture_output=True, encoding="utf-8",
                             stdin=subprocess.DEVNULL,
                             env={**os.environ, "AI_DEV_HOME": str(home), **(env or {})})
        if run.returncode != code:
            raise AssertionError(f"{args}: exit {run.returncode}, expected {code}\n"
                                 f"{run.stdout}{run.stderr}")
        return json.loads(run.stdout) if code == 0 else run.stderr

    def ai(self, project, *args, **options):
        return self.run_cli(self.home, *args, "--root", str(project), **options)

    def folder(self, name):
        path = self.work / name
        path.mkdir()
        return path

    def init(self, project, version=STABLE, **options):
        return self.ai(project, "init", "--version", version, "--source", SOURCE, **options)

    def configure(self, project, **values):
        path = project / ".ai-dev/config.json"
        config = json.loads(path.read_text(encoding="utf-8"))
        config["commands"].update(values)
        path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8", newline="\n")

    def lock(self, project):
        return json.loads((project / ".ai-dev/lock.json").read_text(encoding="utf-8"))

    def test_https_acquisition_matches_the_record(self):
        for version, pin in PINS.items():
            with self.subTest(version=version):
                self.assertEqual(self.fetched[version], {**pin, "network": True})

    def test_first_use_without_a_pin_is_refused(self):
        error = self.run_cli(self.make_home("unpinned"), "fetch", STABLE, "--source", SOURCE, code=2)
        self.assertIn("no trusted pin", error)
        self.assertIn(PINS[STABLE]["commit"], error)

    def test_wrong_pin_and_tampered_cache_are_refused(self):
        home = self.make_home("wrong-pin")
        self.trust(home, STABLE, {**PINS[STABLE], "commit": "0" * 40})
        self.assertIn("differs from the trusted pin",
                      self.run_cli(home, "fetch", STABLE, "--source", SOURCE, code=2))
        tampered = self.work / "tampered"
        shutil.copytree(self.home, tampered)
        manifest = tampered / "cache" / PINS[STABLE]["content_sha256"] / "core/manifest.json"
        manifest.write_bytes(manifest.read_bytes() + b" ")
        self.assertIn("does not match its digest",
                      self.run_cli(tampered, "fetch", STABLE, "--source", SOURCE, code=2))

    def test_offline_with_a_cached_release(self):
        cached = self.run_cli(self.home, "fetch", STABLE, "--source", SOURCE, env=OFFLINE)
        self.assertFalse(cached["network"])
        empty = self.make_home("offline-empty")
        self.trust(empty, STABLE)
        self.assertIn("git failed", self.run_cli(empty, "fetch", STABLE, "--source", SOURCE,
                                                 code=2, env=OFFLINE))
        project = self.folder("offline")
        new_project(project)
        self.init(project, env=OFFLINE)
        self.assertEqual(self.ai(project, "check", env=OFFLINE)["status"], "ok")
        self.ai(project, "rollback", env=OFFLINE)

    def test_new_project_from_the_template(self):
        project = self.folder("new")
        new_project(project)
        before = fixtures.snapshot(project)
        self.ai(project, "init", "--version", STABLE, "--source", SOURCE, "--dry-run")
        self.assertEqual(fixtures.changes(before, project), NOTHING)
        self.init(project)
        changed = fixtures.changes(before, project)
        self.assertEqual(changed["modified"], [".claude/settings.json"])
        self.assertEqual(changed["removed"], [])
        settings = json.loads((project / ".claude/settings.json").read_text(encoding="utf-8"))
        template = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertEqual({k: v for k, v in settings.items() if k != "hooks"}, template)
        self.assertEqual(self.ai(project, "check")["commit"], PINS[STABLE]["commit"])

        config = json.loads((project / ".ai-dev/config.json").read_text(encoding="utf-8"))
        self.assertEqual(set(config["commands"].values()), {None})
        self.assertIn("is not defined", self.ai(project, "command", "test", code=2))
        self.configure(project, test=TEST_COMMAND)
        self.ai(project, "upgrade")
        self.assertEqual(self.ai(project, "command", "test")["argv"], TEST_COMMAND["argv"])
        self.configure(project, build={"argv": ["bash", "-c", "true"]})
        self.assertIn("must not start a shell", self.ai(project, "upgrade", code=2))

    def test_windows_crlf_checkout(self):
        project = self.folder("crlf")
        new_project(project)
        self.init(project)
        git(project, "init", "-q")
        git(project, "-c", "core.autocrlf=false", "add", "-A")
        git(project, "commit", "-q", "-m", "fixture")
        clone = self.work / "crlf-clone"
        git(self.work, "clone", "-q", "-c", "core.autocrlf=true", str(project), str(clone))
        managed = self.lock(clone)["files"][0]["path"]
        self.assertIn(b"\r\n", (clone / managed).read_bytes())
        self.assertEqual(self.ai(clone, "check")["status"], "ok")
        self.assertEqual(self.ai(clone, "upgrade"), {"changes": [], "dry_run": False})

    def test_upgrade_from_the_candidate_and_rollback(self):
        project = self.folder("upgrade")
        fixtures.build("new", project)
        self.init(project, CANDIDATE)
        self.configure(project, test=TEST_COMMAND)
        self.ai(project, "upgrade")
        before, candidate_lock = text_files(project), self.lock(project)

        preview = self.ai(project, "upgrade", "--to", STABLE, "--dry-run")
        self.assertEqual(text_files(project), before)
        self.assertEqual([c["path"] for c in preview["changes"]],
                         [".ai-dev/config.json", ".ai-dev/lock.json"])
        self.ai(project, "upgrade", "--to", STABLE)
        stable_lock = self.lock(project)
        self.assertEqual(self.ai(project, "check")["version"], STABLE)
        upgraded = text_files(project)
        self.assertEqual(set(upgraded), set(before))
        self.assertEqual(sorted(n for n in before if before[n] != upgraded[n]),
                         [".ai-dev/config.json", ".ai-dev/lock.json"])
        # Both releases render the same files, so RC1 native evidence applies.
        self.assertEqual(stable_lock["files"], candidate_lock["files"])
        self.assertEqual(self.ai(project, "command", "test")["argv"], TEST_COMMAND["argv"])

        self.ai(project, "rollback")
        self.assertEqual(text_files(project), before)
        self.assertEqual(self.ai(project, "check")["version"], CANDIDATE)

    def test_migrate_keeps_a_v1_project(self):
        for layout in fixtures.SUPPORTED:
            with self.subTest(layout=layout):
                project = self.folder("migrate-" + layout)
                fixtures.build(layout, project)
                before = fixtures.snapshot(project)
                args = ("migrate", "--version", STABLE, "--source", SOURCE)
                self.ai(project, *args, "--dry-run")
                self.assertEqual(fixtures.changes(before, project), NOTHING)
                self.ai(project, *args)
                changed = fixtures.changes(before, project)
                self.assertEqual((changed["modified"], changed["removed"]), ([], []))
                self.assertEqual(self.ai(project, "check")["status"], "ok")

                migrated = fixtures.snapshot(project)
                self.assertIn("already managed", self.ai(project, *args, code=2))
                self.assertEqual(fixtures.changes(migrated, project), NOTHING)
                self.ai(project, "rollback")
                # A CLAUDE.md-only project keeps the AGENTS.md stub that migrate created.
                left = ["AGENTS.md"] if layout == "old" else []
                self.assertEqual(fixtures.changes(before, project), {**NOTHING, "added": left})

    def test_edited_managed_file_is_never_overwritten(self):
        project = self.folder("drift")
        new_project(project)
        self.init(project, CANDIDATE)
        managed = project / self.lock(project)["files"][0]["path"]
        managed.write_bytes(managed.read_bytes() + b"project edit\n")
        before = fixtures.snapshot(project)
        self.ai(project, "check", code=2)
        self.ai(project, "upgrade", "--to", STABLE, code=2)
        self.assertEqual(fixtures.changes(before, project), NOTHING)


if __name__ == "__main__":
    unittest.main()
