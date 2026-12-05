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

Duplication and conflicts:

| Topic | Finding | Proposed action | Status |
|---|---|---|---|
| Standards usage | `AGENTS.md` "Project standards" and "Convenções de código" overlap | Merge into one section | Needs approval |
| Project purpose | "Project setup" and "Propósito do projeto" are two placeholders | Keep one | Needs approval |
| MUST exceptions | One text asks for user confirmation and `DA-###`; the other for human approval, authority and rationale | Adopt the stricter wording | Needs approval |
| Language | "Controlled English" for technical artifacts; template, standards and changelog are in Portuguese | Choose the language per artifact type | Needs decision |
| Pointers | `docs/standards/README.md` and GEN-090 still name `CLAUDE.md` | Point to `AGENTS.md` | Needs approval (standards preserved for now) |
| Legacy v1 plugin | Its commands refer to "the project's CLAUDE.md" | Verify v1 follows the import | Not verified |

## Plan and acceptance

- [x] Audit, ownership classes and conflict matrix
- [x] `AGENTS.md` canonical, thin `CLAUDE.md`
- [x] Claude-only native checklist
- [ ] Resolve the matrix items that need approval or decision
- [ ] E16: integrate structured config, pinned revision and generated artifacts.
  Depends on my-skills E15 contracts. No competing schema here. Accept when a
  new project needs no manual setup of eight agents; v2 stays opt-in and
  unfinished v1 executions keep working.
- [ ] Disposable legacy and new-project validation on Linux and Windows.
  Depends on my-skills W01–W04 and E15. Accept when dry-run changes nothing,
  fresh checkout passes `check`, upgrade and rollback keep user files and
  `.flow/`, and conflicts appear before any removal.
- [ ] End-to-end feature workflow to a validated PR without legacy flow.
  Depends on E13, E14 and E17. Covers ambiguity, decision, code, independent
  synthetic tests, finding and correction, delta review, interruption and
  resume, CI. Human merge only.
- [ ] Final README, onboarding, limitations, changelog and exact compatible
  revision (E16/E18). `1598c83` is a tested revision, not a compatible release.

Regression checks: instruction text preserved; user files unchanged by `init`;
dry-run writes nothing; rollback restores the original tree.
