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

- **DA-004** The strict MUST wording replaces the weaker wording in `AGENTS.md`
  (intro, rules 2 and 4) and in `docs/standards/README.md`. Starter CI runs the
  template checks. `migrate-legacy-claude` follows proposal A, owned by
  my-skills. Authority:
  [integration response](https://github.com/thalleslima8/ai-starter-kit/pull/1#issuecomment-7440943714).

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

## MUST policy mapping (DA-004)

| Before | After |
|---|---|
| Intro: only an explicit user instruction | Only an exception that meets "MUST exceptions" |
| Rule 2: explicit user authorization | Approved exception; the list of invalid reasons is unchanged |
| Rule 4: proceed with confirmation | DEVE: verified approval, authority, scope, justification. DEVERIA: confirmation. `DA-###` unchanged |
| Standards README: a recorded decision permits deviation | An approved exception; a record or agent consensus alone does not |
| `DA-004` example | Adds approver and scope |

Rule 3 (DEVERIA) is unchanged. Runtime enforcement belongs to my-skills.

## v1 plugin compatibility (my-skills `ecfa286`, `plugins/` equals `b6f85c1`)

- Commands, agents and skills refer to "the project's CLAUDE.md". Claude Code
  loads the imported `AGENTS.md` with it. Flows that read the file with a tool
  see only the import line and must follow it.
- **Incompatible:** `migrate-legacy-claude` downloads only the kit `CLAUDE.md`
  as a template and writes under its former headings. That file is now thin.
- Decision: proposal A. my-skills owns the fix; this repository only provides
  template fixtures and acceptance requirements. Do not merge until a pinned
  corrected framework passes them.

Template fixtures: old layout is `CLAUDE.md` at `50f7ce8`; new layout is
`AGENTS.md` and `CLAUDE.md` of this branch. Acceptance:

1. Resolve the layout explicitly and fetch both files from one revision.
2. Old layout: keep today's behavior, writing into `CLAUDE.md`.
3. New layout: write generic rules under the `AGENTS.md` headings "Convenções de
   código", "Task management", "Convenções de commit" and "Stack e camadas
   específicas do projeto" (with "Testes" and QA subsections); keep `CLAUDE.md`
   thin with `@AGENTS.md`.
4. Existing project with its own `CLAUDE.md`: preserve it; add no duplicates.
5. Fail without changes on a missing or conflicting file.
6. A second run changes nothing.
7. Check that `qa.md` and other readers of `CLAUDE.md` find the QA values.

## E16 integration plan

Status: proposal. E15 contracts are a
[published proposal](https://github.com/thalleslima8/ai-starter-kit/pull/1#issuecomment-7440517746)
(my-skills `81e4a30`), not approved. Do not ship its files or schemas.

| Step | Work in this repository | Depends on | Accept when | Regression |
|---|---|---|---|---|
| 1 | Review the E15 config and lockfile proposal for template needs | E15 proposal | Gaps are reported on the PR | None (review) |
| 2 | Add the project config with a pinned framework version, using the E15 schema | Approved E15 contracts | `ai-dev check` accepts it; no local schema | Config validation, offline check |
| 3 | Decide with the maintainer: commit generated adapters or generate at onboarding; add the lockfile | Step 2 | New project needs no manual setup of eight agents; v2 stays opt-in | Fresh checkout on Linux and Windows |
| 4 | Update onboarding for existing projects | E15 migrate and upgrade | Dry-run writes nothing; conflicts show before removal; v1 `.flow/` runs continue | Legacy copy: migrate, upgrade, rollback |
| 5 | Record the exact compatible framework revision and limitations | E13, E14, E17 | Feature workflow reaches a validated PR; human merge | E18 evals |

Open decisions: step 3 distribution of generated files; v1 compatibility
proposal A or B.

## E15 acceptance fixtures (plan only)

| Fixture | Expected after E15 is implemented |
|---|---|
| New project from this template | Config and lock are committed; no manual agent setup |
| Two projects on different versions | One CLI serves both |
| Project with a `2.0.0-dev` manifest | `upgrade` asks for the source version, previews, and rolls back |
| Fresh offline checkout with cached version | `check` passes |
| Tag moved after lock | The mismatch is an error |
| Legacy project with `.flow/` | User files and `.flow/` stay unchanged |

Waiting on the maintainer: Git and network access, CLI packaging, first trust.

## Starter CI

`.github/workflows/template-checks.yml` runs
`python -m unittest discover -s tests -v` on pull requests, on Linux and
Windows, with read-only permissions, full history and no secrets or model
calls. It does not replace native tests.

## Pending work

- [x] Audit, ownership classes and consolidation
- [x] `AGENTS.md` canonical, thin `CLAUDE.md`, references updated
- [x] Link, copy method and preservation checks
- [ ] v1 compatibility fix for `migrate-legacy-claude`
- [ ] E16 steps 1 to 5
- [ ] Explicit cross-version upgrade and rollback (E15)
- [ ] Independent contexts and end-to-end runtime (E13, E14, E17)
