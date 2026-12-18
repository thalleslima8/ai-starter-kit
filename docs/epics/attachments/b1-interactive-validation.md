# Interactive validation of `migrate-legacy-claude` (B1)

For the maintainer. An agent must not run this procedure or approve for you.
It covers the old layout (`CLAUDE.md` only) and the split layout (`CLAUDE.md`
that imports `AGENTS.md`) with disposable, synthetic projects.

## Rules

- Approve or refuse each permission request yourself, one at a time.
- Do not use `--allowedTools`, auto mode or a permission bypass. Do not select
  an option that allows all edits for the session.
- Do not create, copy or delete files for the skill. If it cannot do a step after
  your approval, record that step as manual.

## Prepare (PowerShell, from the kit repository)

```powershell
$Work = "$HOME\b1-validation"          # must not exist, or be empty
python tests\interactive_b1.py prepare $Work
git clone --branch v2.0.0 https://github.com/thalleslima8/my-skills "$Work\my-skills"
claude --version
```

Each fixture has a local command, a custom `.claude/settings.json` with a
harmless hook, `.flow/` state and documents.

## Run, once for `old` and once for `new`

1. Start a session:

   ```powershell
   Set-Location "$Work\old"
   claude --model claude-sonnet-5-5 --permission-mode default --setting-sources project --strict-mcp-config --plugin-dir "$Work\my-skills\plugins\workflow"
   ```

2. Type: `Use the workflow:migrate-legacy-claude skill to migrate this project.
   Do the dry-run report first and wait for my confirmation.`
3. Before you confirm, run `git status --short` in another terminal. Expected:
   no output.
4. To confirm, choose to **replace** `spike.md` (move its rule, then remove it).
5. Approve or refuse each request. Note any request that was refused without
   asking you, and any step that you had to do by hand.
6. Note the session ID from `/status`, then exit.
7. From the kit repository:

   ```powershell
   python tests\interactive_b1.py verify $Work old
   python tests\interactive_b1.py snapshot $Work old
   ```

8. Start a **new** session as in step 1 and repeat step 2. Do not confirm a
   write. Then:

   ```powershell
   python tests\interactive_b1.py unchanged $Work old
   ```

Repeat steps 1 to 8 with `new`.

## Record

| Item | `old` | `new` |
|---|---|---|
| Client version | | |
| Session ID, first and second run | | |
| Dry-run wrote nothing (step 3) | | |
| `verify` result | | |
| `unchanged` result | | |
| Manual steps (none, or list) | | |
| Requests that you refused | | |

A layout passes only with `PASS` for both checks and no manual step. Send the
table as a comment on PR #1.
