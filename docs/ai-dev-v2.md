# Optional v2 workflows for Claude Code

This repository provides project guidance, standards and configuration
conventions. It does not contain role profiles, skills, workflows or gate code.
[my-skills](https://github.com/thalleslima8/my-skills) owns them. The `ai-dev`
CLI renders them from a pinned release.

The legacy Claude Code plugins keep working. v2 is opt-in for each project.

**Release status.** The first v2 version is the validation pre-release
`2.0.0-rc.1` (tag `v2.0.0-rc.1`). It is for evaluation only, not a stable
release. If `ai-dev fetch 2.0.0-rc.1` does not find the tag, the maintainer has
not published it yet.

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

One initial `/v2-task` request is the approval only when all of these are
true:

- the request has an `Acceptance:` section;
- the request repeats the text of each requirement, and the `Acceptance:`
  section repeats the text of each acceptance criterion (case and spaces are
  ignored);
- the request names each scope path as a literal file. A folder or a pattern
  needs the typed approval;
- the run writes a reduced specification without errors or open questions.

Otherwise type the `/v2-approve` line.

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
- Credential files, enforced during an active run: the hooks identify a
  credential file by its name only (for example `.env`, `.env.local`, `*.pem`,
  `secrets.json`). They refuse:
  - a read that names a credential file, or a path that resolves to one
    through a link;
  - a Grep whose folder holds a credential file that its `glob` or `type` does
    not leave out. The refusal prints an exclusion glob, for example
    `!{.env,secrets.json}`, that the hook accepts. A Grep outside the project,
    or over a folder that holds more than 20,000 entries, is refused;
  - Git output that can print a credential file that Git tracks or that a
    commit of a branch, tag or reflog added: the patch of `git show`,
    `git diff` and `git log -p`, the lines of `--check`, and `git status -v`.
    Add `--stat` or `--name-only`, or end the command with paths that leave
    the file out (the refusal prints `-- . ':(exclude)<path>'`). While such a
    file is known, patch output takes only commits, ranges of commits and
    paths after `--`: a `rev:path`, a tree, a blob, a tag of a tree or a blob,
    `git log --all` and a path before `--` are refused;
  - `git show` or `git diff` of a file named by an object ID or a tag, and
    `git show --all`;
  - `gh pr diff` in a form other than `gh pr diff --name-only` or
    `gh pr diff <number> --name-only`, and a `gh` flag with a value, for
    example `--name-only=false`;
  - every `gh api` call outside an allow list: `GET` of the pull request, its
    reviews, review comments and issue comments (paging fields and a JSON
    Accept header only), and GraphQL review-thread reads and the one thread
    reply. Review comment diff hunks are refused while Git tracks or once
    tracked a credential file.
- Credential files, not covered: tool calls outside an active run; a
  credential file with another name; the output of the project commands that
  `ai-dev flow verify` runs; Git objects that no branch, tag or reflog reaches;
  other `gh` output, for example CI logs and the text that a person wrote in a
  pull request comment or review. Keep credentials out of the project.
- Optional, applied by you: Claude Code `permissions.deny` rules in
  `.claude/settings.json` also apply outside a run. `ai-dev` does not write
  them, and keeps them when it updates the file. Example:
  `"permissions": {"deny": ["Read(./.env)", "Read(./.env.*)", "Read(./**/secrets.json)"]}`.
  Check in the Claude Code version in use that each pattern refuses Read, Grep
  and Glob as expected.
- Do not start Claude Code with permission bypass. v2 does not support it.
- Headless use (`claude -p`): Claude Code still asks for approval of shell
  commands, and v2 grants none: it adds no `permissions.allow` rule. Nobody can
  answer the request in `-p` mode (check this in the Claude Code version in
  use). Allow the commands in your own settings, or
  use an interactive session.
- Claude Code is the only validated harness. GitHub Copilot is
  **DEFERRED — NOT VALIDATED**: profiles can be generated, but no native
  compatibility is claimed.

## Validation record

Record the starter and my-skills revisions, the Claude Code version, and pass,
fail or not run for each item. Missing evidence is never a pass. The current
record is in `specs/evidence.md` of my-skills.
