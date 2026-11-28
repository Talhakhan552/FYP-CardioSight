# Setting up Claude Code for CardioSight

## Each member, once

1. Install Git. On Windows, install Git for Windows so Claude Code can use its Bash tool;
   without it, Claude Code falls back to PowerShell.
2. Install Claude Code (or use the Code tab in the Claude desktop app):
   - Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`
   - macOS, Linux or WSL: `curl -fsSL https://claude.ai/install.sh | bash`

   Open a new terminal and run `claude --version` to check it worked.
3. Run `claude` once and log in through the browser with your Claude account.
4. Clone the repository, then from its root:
   ```
   python -m venv .venv
   .venv\Scripts\activate          (Windows)   or   source .venv/bin/activate
   pip install -e ".[dev]"
   pytest -q
   ```
   Expected result: 4 passed, 2 xfailed. The two xfails are Talha's first task.
5. Put the datasets under `data/` as described in `docs/DATA_AND_LICENSING.md`.

## First member only: add this kit to the repository

1. Copy everything inside `cardiosight-starter/` into the repository root, including the hidden
   `.claude/` folder and `.gitignore`.
2. Run `git status` and confirm no data, video, DICOM or weight files are listed.
3. Commit with `chore: add project scaffold and Claude Code setup`, push, and ask the others to pull.

## Starting a session

1. Open a terminal at the repository root and run `claude`.
2. Accept the workspace trust prompt. The allow rules in `.claude/settings.json` apply only after
   you trust the folder.
3. Run `/context` and check that `CLAUDE.md` appears under Memory files. The files in
   `.claude/rules/` load automatically when Claude works on matching files.
4. Type `/` and check that `verify`, `implement-step` and `progress-log` are listed.

## Daily workflow

- Work on a branch per task, for example `git switch -c talha/cardiac-simpson`.
- Describe the task in plain language, or run `/implement-step cardiac.simpson.disc_diameters`.
- For changes across several packages or to `models.py`, switch to plan mode first
  (Shift+Tab) and review the plan before Claude edits anything.
- Run `/verify` before committing. Claude may commit locally; you push and open a pull request
  with `Closes #<issue>` in its description.
- Merging: CI must be green and one teammate other than the author must approve.
  `.github/CODEOWNERS` requests the package owner and a review partner automatically
  (Arslan with Talha, Umair with Abdul Hadi). After approval the author squash-merges and
  deletes the branch. Nobody pushes directly to `main`.
- Run `/progress-log` before each meeting with Dr. Minhas.
- Personal notes for Claude go in `CLAUDE.local.md`, which is gitignored.

## What each file does

| File | Purpose | Loaded |
| --- | --- | --- |
| `CLAUDE.md` | Project facts, hard rules, commands, ownership, conventions | Every session |
| `.claude/rules/analysis-core.md` | Data contracts and rules for the analysis packages | When Claude touches core files |
| `.claude/rules/app-ui.md` | Threading, correction and disclaimer rules for Qt code | When Claude touches `app/` or `ui/` |
| `.claude/rules/training.md` | Dataset roles, seeds, export and quantisation rules | When Claude touches `training/` |
| `.claude/rules/tests.md` | Synthetic data and analytic answers only | When Claude touches `tests/` |
| `.claude/skills/verify/` | `/verify`: ruff and pytest | On request; Claude also uses it before commits |
| `.claude/skills/implement-step/` | `/implement-step <path>`: implement a stub test-first | On request only |
| `.claude/skills/progress-log/` | `/progress-log`: update `docs/PROGRESS.md` from git history | On request only |
| `.claude/settings.json` | Pre-approves tests, lint and local git; blocks `git push` and reads of `data/`, `weights/`, `runs/` | Every session, after workspace trust |
| `docs/*.md` | Brief, architecture, decisions, data rules, progress | Read by Claude when relevant |

## Enforced versus advisory

- `CLAUDE.md`, rules and skills guide Claude's behaviour but are not enforced.
- The deny rules in `.claude/settings.json` are enforced by Claude Code. They stop Claude's own
  file tools and matching shell commands; they do not stop a Python script that opens files itself.
- `tests/test_architecture.py` enforces the no-Qt rule for the analysis core in every test run.

## Keeping the setup healthy

- Keep `CLAUDE.md` under 200 lines. Add a rule only when Claude makes the same mistake twice.
- Review changes to `CLAUDE.md` and `.claude/` in pull requests like code.
- When an Open item in `docs/DECISIONS.md` is settled, move it to Agreed in the same commit as any
  code it affects.

## Official documentation

- Memory and CLAUDE.md: https://code.claude.com/docs/en/memory
- Skills: https://code.claude.com/docs/en/skills
- Permissions: https://code.claude.com/docs/en/permissions
- Quickstart: https://code.claude.com/docs/en/quickstart
