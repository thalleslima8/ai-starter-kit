# Optional v2 workflows for Claude Code

This repository provides project guidance, standards and configuration
conventions. It does not contain role profiles, skills, workflows or gate code.
[my-skills](https://github.com/thalleslima8/my-skills) owns them. The `ai-dev`
CLI renders them from a pinned release.

The legacy Claude Code plugins keep working. v2 is opt-in for each project.

**Release status.** No v2 release tag is published yet. Until the maintainer
publishes one, `init` has no v2 version to fetch, and v2 adoption is for
evaluation only.

## Requirements

- Git, Python 3.10 or later, and Claude Code.
- A `bash` shell on `PATH`. On Windows, use Git Bash.
- The `ai-dev` command on `PATH`: `pip install /path/to/my-skills` or `pipx`.
  The project hooks call it. Without it, a project with an active run refuses
  tool calls.

## Set up

1. Name the release origin in `~/.ai-dev/sources.json`:
   `{"sources": ["https://github.com/thalleslima8/my-skills"]}`.
2. Fetch the version once and compare the commit with an independent record:
   `ai-dev fetch <version> --source https://github.com/thalleslima8/my-skills`.
3. New project: `ai-dev init --version <version> --source <url>`.
   Existing project: `ai-dev migrate --version <version> --source <url> --dry-run`,
   review the list, then run it without `--dry-run`.
4. Edit `.ai-dev/config.json`:
   - `commands.test`, and `build` or `lint` when the project has them, as
     argument lists. This file is the only source of executable commands.
   - `testing.data`: `"synthetic"` or `"disposable"`. Set it only when the
     tests cannot reach production data or services.
   - Optional `models` (per role) and `limits` (correction rounds).
5. Run `ai-dev upgrade`, `ai-dev check`, and commit the generated files.

`ai-dev` adds its hooks to `.claude/settings.json` and keeps every other
setting. It does not edit `CLAUDE.md` or an existing `AGENTS.md`. If a project
has no `AGENTS.md`, `init` creates a short one that the project then owns.

## Use

Type one command in Claude Code:

| Command | Purpose |
|---|---|
| `/v2-spec <request>` | Write and approve a specification. No product change |
| `/v2-feature <spec-id>` | Implement an approved specification |
| `/v2-task <request>` | A limited change with a reduced specification |
| `/v2-bugfix <report>` | Reproduce, correct and verify a defect |
| `/v2-review [base]` | Independent read-only review |
| `/v2-pr-feedback <spec-id>` | Triage and resolve pull request comments |
| `/v2-resume` | Continue a stopped or interrupted run |

Specifications live in `specs/<id>-<name>/`. Requirements use EARS sentences
and acceptance uses Gherkin steps. Only you approve a specification: the run
shows the line `/v2-approve <id> <digest>` for you to type. A change to the
approved sections needs a new approval. `/v2-stop` suspends a run.

If one initial `/v2-task` request has an `Acceptance:` section and the reduced
specification repeats each criterion word for word, that request is the
approval.

The workflows never merge. You accept the delivery and authorize the merge.

## Existing projects

- Keep v1 commands, plugins and `.flow/` state. Finish an active v1 run with v1.
- `ai-dev` refuses to overwrite a file that it does not manage, and a managed
  file that you edited.
- `ai-dev rollback` undoes the last framework change. Your settings, documents
  and code stay.

## Limits

- The hooks refuse tool calls during a run. They are not an operating system
  sandbox. `ai-dev flow verify` runs your project commands with your rights,
  without variables whose names look like credentials.
- Do not start Claude Code with permission bypass. v2 does not support it.
- Claude Code is the only validated harness. GitHub Copilot is
  **DEFERRED — NOT VALIDATED**: profiles can be generated, but no native
  compatibility is claimed.

## Validation record

Record the starter and my-skills revisions, the Claude Code version, and pass,
fail or not run for each item. Missing evidence is never a pass. The current
record is in `specs/evidence.md` of my-skills.
