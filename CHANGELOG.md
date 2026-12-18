# Changelog

Mudanças relevantes deste repositório. O formato segue o
[Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). O repositório não
publica versões, então as entradas antigas são agrupadas por data.

## [Unreleased]

### Changed

- `docs/ai-dev-v2.md`, `AGENTS.md` and `README.md`: v2 onboarding now describes
  the native `/v2-*` workflows, the specification conventions and one source of
  executable commands. It replaces the read-only profile description.
- `docs/ai-dev-v2.md` and `README.md`: onboarding targets the stable release
  `2.0.0` with its commit and content digest, the `ai-dev` install command, the
  first-use pin, upgrade from `2.0.0-rc.1`, rollback, offline use, and the
  difference between `migrate-legacy-claude` and `ai-dev migrate`. It lists the
  accepted limitations U-1 to U-5 and the credential file limits of the hooks.

### Added

- `tests/acceptance_release.py`: integration checks against the real release
  over HTTPS, run by CI on Linux and Windows. No model runs. It includes custom
  settings and hooks, unrelated files, and the safe migration order.
- `tests/acceptance_limaj.py`: runs the proposed `limaj-framework` procedure on
  a copy of its real `template-backend`.
- A patch proposal for the `limaj-framework` documentation and a procedure for
  interactive migration validation, in `docs/epics/attachments/`.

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
- The limaj copy method copies nothing when a target exists. Before, it could
  overwrite instruction files or nest `.claude/` and `docs/standards/`.
- The guide no longer suggests deleting the `AGENTS.md` that `ai-dev migrate`
  creates.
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
