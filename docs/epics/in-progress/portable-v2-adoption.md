# Portable v2 adoption (E16/E18, starter kit)

Última revisão: 2026-12-05

Source: [maintainer review](https://github.com/thalleslima8/ai-starter-kit/pull/1#issuecomment-7439116934).
This file is kit history. Remove it from projects created from the kit.

## Decisions

- **DA-001** GitHub Copilot native validation is DEFERRED — NOT VALIDATED.
  Claude Code is the only required native harness for this release. Adapter and
  harness-independent contracts stay. Reason: maintainer scope decision in the
  review above; no subscription is required.
- **DA-002** `AGENTS.md` is canonical for generic instructions and `CLAUDE.md`
  imports it. Reason: one source for every harness, requested in the same
  review. Text moved from `CLAUDE.md` is unchanged. Merge is the approval gate.

- **DA-003** Standards and purpose sections are consolidated; MUST exceptions
  use the stricter policy; new technical artifacts are in English; generic
  references in `docs/standards/` point to `AGENTS.md`. Reason and authority:
  [integration response](https://github.com/thalleslima8/ai-starter-kit/pull/1#issuecomment-7440141093),
  Q2 to Q5.

## Audit

Ownership classes:

| Item | Class |
|---|---|
| `docs/standards/` | Kit-owned, copied to projects |
| `AGENTS.md` | Project-owned after creation |
| `CLAUDE.md` | Harness-specific (Claude Code) |
| `.claude/settings.json` (marketplace, `workflow` plugin) | Harness-specific, legacy v1 |
| Generated `v2-*` agents and skills, `.ai-dev/` | Framework-managed (my-skills) |
| `.claude/settings.local.json` | Local customization, not tracked |

The repository tracks no MCP configuration, custom skills or agents, ADRs,
earlier epics or `.flow/` state. Projects that have them keep them.

## Consolidation mapping

| Before (`8924696`) | After |
|---|---|
| Project setup: purpose, runtimes, commands | "Propósito do projeto" |
| Project standards: read general and area standards | "Convenções de código", file list and rule 1 |
| Project standards: cite rule ID in reviews | "Convenções de código", rule 6 |
| Project standards: human approval and `DA-###` for MUST | "MUST exceptions" (stricter) |
| Acceptance criteria, disposable data, language, merge bullets | "Delivery and safety" (language updated by DA-003) |

Open semantic conflicts, reported and not changed:

- "Convenções de código" (intro, rules 2 and 4) accepts a user instruction or
  confirmation. "MUST exceptions" prevails; the original wording stays.
- `docs/standards/README.md` says a recorded decision permits a MUST deviation
  and ranks `DA-###` above project conventions. A record alone no longer
  authorizes. Runtime enforcement belongs to my-skills.

## v1 plugin compatibility (my-skills `ecfa286`, `plugins/` equals `b6f85c1`)

- Commands, agents and skills refer to "the project's CLAUDE.md". Claude Code
  loads the imported `AGENTS.md` with it. Flows that read the file with a tool
  see only the import line and must follow it.
- **Incompatible:** `migrate-legacy-claude` downloads only the kit `CLAUDE.md`
  as a template and writes under its former headings. That file is now thin.
- Proposal A (recommended): in my-skills, fetch `AGENTS.md` and `CLAUDE.md` and
  write extracted rules into `AGENTS.md`. Proposal B: restore the headings in
  `CLAUDE.md` and revert DA-002, which duplicates content. Do not merge before
  one is applied.

## E16 integration plan

Status: proposal. E15 contracts are not published in this repository.

| Step | Work in this repository | Depends on | Accept when | Regression |
|---|---|---|---|---|
| 1 | Review the E15 config and lockfile proposal for template needs | E15 proposal | Gaps are reported on the PR | None (review) |
| 2 | Add the project config with a pinned framework version, using the E15 schema | Approved E15 contracts | `ai-dev check` accepts it; no local schema | Config validation, offline check |
| 3 | Decide with the maintainer: commit generated adapters or generate at onboarding; add the lockfile | Step 2 | New project needs no manual setup of eight agents; v2 stays opt-in | Fresh checkout on Linux and Windows |
| 4 | Update onboarding for existing projects | E15 migrate and upgrade | Dry-run writes nothing; conflicts show before removal; v1 `.flow/` runs continue | Legacy copy: migrate, upgrade, rollback |
| 5 | Record the exact compatible framework revision and limitations | E13, E14, E17 | Feature workflow reaches a validated PR; human merge | E18 evals |

Open decisions: step 3 distribution of generated files; v1 compatibility
proposal A or B.

## Proposed CI (not enabled)

Run `python -m unittest discover -s tests -v` on pull requests, on Linux and
Windows, with full history (`fetch-depth: 0`) for the preservation check. This
is starter CI; framework CI does not cover this repository.

## Pending work

- [x] Audit, ownership classes and consolidation
- [x] `AGENTS.md` canonical, thin `CLAUDE.md`, references updated
- [x] Link, copy method and preservation checks
- [ ] v1 compatibility fix for `migrate-legacy-claude`
- [ ] E16 steps 1 to 5
- [ ] Explicit cross-version upgrade and rollback (E15)
- [ ] Independent contexts and end-to-end runtime (E13, E14, E17)
