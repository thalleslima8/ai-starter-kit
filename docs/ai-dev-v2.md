# Portable AI development setup

This repository provides project guidance and standards. It does not publish
its own role profiles, skills or workflows. The source of truth is
[my-skills](https://github.com/thalleslima8/my-skills). The CLI renders provider
assets from a pinned, separately reviewed checkout.

## New project

1. Create your project from this template, or add this repository's
   `AGENTS.md` and `docs/standards/` to an existing application starter.
2. Replace the project setup placeholders in `AGENTS.md`. If you use Claude
   Code and keep the template's legacy `CLAUDE.md`, keep it for compatibility
   or add `@AGENTS.md` to your own copy after reviewing both files for overlap.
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

## Operational boundary

V2 profiles ship with read-only tool lists. A trusted host is required for
scoped writes, authenticated human approvals and isolated tests. Do not
replace its controls with prompt instructions, and do not enable unrestricted
tools to compensate. Keep legacy marketplace onboarding until native v2
integration has been validated in the interfaces you use.
