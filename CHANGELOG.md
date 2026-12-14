# Changelog

Mudanças relevantes deste repositório. O formato segue o
[Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). O repositório não
publica versões, então as entradas antigas são agrupadas por data.

## [Unreleased]

### Changed

- `docs/ai-dev-v2.md`, `AGENTS.md` and `README.md`: v2 onboarding now describes
  the native `/v2-*` workflows, the specification conventions and one source of
  executable commands. It replaces the read-only profile description.
- `docs/ai-dev-v2.md` and `README.md`: the release status names the validation pre-release
  `2.0.0-rc.1` (evaluation only). Limits state which credential file access the
  hooks refuse during a run, what they do not cover, and the optional
  `permissions.deny` rules that a person applies.
- `docs/ai-dev-v2.md`: the conditions under which a `/v2-task` request is the
  approval now match the check (requirement texts, literal scope paths, an
  `Acceptance:` section, a reduced specification without open questions). The
  credential limits name the `git status -v`, object ID and `gh api` cases:
  `gh api` is an allow list, `gh pr diff` runs only with `--name-only`, and
  patch output takes commits only while a credential file is known.
  Limits state that v2 grants no shell permission in headless use (`claude -p`).

### Added

- `AGENTS.md`: portable project guide for agents.
- `docs/ai-dev-v2.md`: optional v2 onboarding, generated from `my-skills`, with
  a native validation checklist for Claude Code only.
- v2 onboarding section in `README.md`, and this changelog.
- Epic `docs/epics/in-progress/portable-v2-adoption.md` with audit, plan and
  decisions.
- Template checks in `tests/`, run by CI on Linux and Windows.
- Synthetic project fixtures for migration acceptance.

### Changed

- `AGENTS.md` is the canonical source of generic instructions. `CLAUDE.md`
  imports it. Duplicate standards and purpose sections are consolidated.
- MUST exceptions need verified human approval, scope, justification and a
  `DA-###` record.
- New technical artifacts are written in English.
- `docs/standards/` points to `AGENTS.md`.
- GitHub Copilot native validation is deferred and not validated.

### Fixed

- The limaj copy method now copies the v2 guide that `AGENTS.md` links to.
- New projects in other stacks no longer keep the kit CI, which fails without
  the kit tests.

## 2026-10-02

### Adicionado

- Padrões de código agnósticos em `docs/standards/`.

## 2026-09-20

### Adicionado

- `CLAUDE.md` genérico e `.claude/settings.json`.

### Alterado

- Terminologia de `CLAUDE.md` e `README.md` padronizada.
