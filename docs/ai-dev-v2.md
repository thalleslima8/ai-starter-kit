# Portable AI development setup

This repository provides project guidance and standards. It does not publish
its own role profiles, skills or workflows. The source of truth is
[my-skills](https://github.com/thalleslima8/my-skills). The CLI renders provider
assets from a pinned, separately reviewed checkout.

## New project

1. Create your project from this template, or add this repository's
   `AGENTS.md` and `docs/standards/` to an existing application starter.
   Remove the kit-only files from a project created from this template:
   `docs/epics/`, `tests/`, `.github/workflows/template-checks.yml` and
   `CHANGELOG.md`.
2. Replace the placeholders in `AGENTS.md`. Keep `CLAUDE.md` as the thin
   Claude Code layer that imports it with `@AGENTS.md`.
3. Check out the intended my-skills revision, then run:

   ```sh
   /path/to/my-skills/ai-dev init --root . --adapter claude-code
   /path/to/my-skills/ai-dev adapter add github-copilot --root .
   /path/to/my-skills/ai-dev check --root .
   ```

   Use `--adapter github-copilot` instead for a Copilot-first project. Commit
   generated assets and their ownership manifest according to project policy.
   Exclude transient files under `.ai-dev/` where applicable.

## Existing project

1. Start with a clean feature branch. Keep existing commands, plugins and
   `.flow/` state unchanged. Finish an active v1 session with its original tooling.
2. Run `/path/to/my-skills/ai-dev migrate --root . --dry-run`. Review the report.
3. Run the same command without `--dry-run`. Run `ai-dev check --root .`,
   inspect the Git diff and exercise one disposable project task before adoption.
4. If needed, run `ai-dev rollback --root . --dry-run`, then run again without
   the flag. Rollback preserves local user guidance and refuses edited managed files.

A project with its own `CLAUDE.md` keeps it. `ai-dev` does not edit
`CLAUDE.md` or `AGENTS.md`. To make `AGENTS.md` canonical, move generic
instructions into it, prove that no instruction was lost, get maintainer
approval, then leave `@AGENTS.md` and Claude-only content in `CLAUDE.md`.

## Native validation checklist (Claude Code only)

GitHub Copilot native validation is **DEFERRED — NOT VALIDATED**. The adapter
can still be generated, but no native compatibility is claimed and no Copilot
subscription is required.

Run in disposable copies with synthetic data. Record the starter and my-skills
revisions, the Claude Code version, and pass, fail or skipped for each item.
Missing evidence is never a pass.

- [ ] New project: `init --adapter claude-code` and `check` report 20 managed
  files; `AGENTS.md`, `CLAUDE.md` and `.claude/settings.json` are unchanged.
- [ ] Claude Code loads the instructions imported from `AGENTS.md`.
- [ ] Claude Code discovers eight v2 profiles and twelve v2 skills.
- [ ] Each v2 profile gets only read-only tools.
- [ ] Legacy copy: `migrate --dry-run` changes nothing.
- [ ] Legacy copy: `migrate`, `check` and `rollback` keep user files and
  `.flow/` state.
- [ ] Fresh Git checkout of an initialized project passes `check`.
- [ ] Explicit upgrade and rollback keep user files.

### Evidence

Starter `5480c66`, my-skills `ecfa286`, Claude Code 2.1.316, Windows 11, Git
Bash, 2026-12-05. Disposable copies, synthetic data. This is one run on one
host; it does not tick the checklist for later revisions.

| Item | Result |
|---|---|
| New project `init` and `check` (20 files); user files unchanged | PASS |
| Imported instructions loaded | PASS |
| Eight profiles and twelve skills discovered | PASS |
| Profiles have read-only tools; requested write and shell produced no file | PASS (no write or shell tool exists to call) |
| Legacy dry-run, migrate, check, rollback | PASS |
| Fresh checkout with `core.autocrlf=true` | PASS |
| Cross-version upgrade and rollback | UNVERIFIED (E15) |
| Linux | UNVERIFIED |
| GitHub Copilot | DEFERRED — NOT VALIDATED |

## Operational boundary

V2 profiles ship with read-only tool lists. A trusted host is required for
scoped writes, authenticated human approvals and isolated tests. Do not
replace its controls with prompt instructions, and do not enable unrestricted
tools to compensate. Keep legacy marketplace onboarding until native v2
integration has been validated in the interfaces you use.
