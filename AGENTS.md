# AGENTS.md

Primary instructions for AI coding assistants working in this repository. Read first, every session. Architecture rules and gotchas are
in `CLAUDE.md` (they apply to every harness, not only Claude Code); `README.md` has the concept and the architecture diagram.

## Project context

- **Language / stack**: Python 3.12 backend (FastAPI, SQLAlchemy 2, Alembic, Pydantic v2) in `backend/`; web UI in `web/`; everything
  runs as Docker containers from `compose.yaml` on the operator's laptop. PostgreSQL for metadata.
- **Related repos**: [delivery_bot_core](https://github.com/leonst2/delivery_bot_core) (ROS 2 stack; hosts the robot agent the hub talks
  to) and [delivery_bot_sim](https://github.com/leonst2/delivery_bot_sim) (Unity simulation; produces the maps). The hub never speaks ROS.
- **Package manager**: pip with pinned requirements in `backend/requirements.txt` (installed in the image only).
- **Build**: `docker compose build`.
- **Test**: `docker compose run --rm backend pytest`.
- **Lint / format**: `docker compose run --rm backend ruff check .` and `ruff format --check .`.
- **Run locally**: `cp .env.example .env`, then `docker compose up -d`; UI at http://localhost:8080, API docs at
  http://localhost:8080/api/docs.
- **CI commands** (must pass before merge): image build, ruff, pytest (planned: `.github/workflows/`).
- **Module / dependency boundaries**: no ROS code or ROS dependencies in this repo. Robot access only through the agent's versioned API
  (`contracts/`, pinned to a core version). Robot-side work is a follow-up in `delivery_bot_core`.
- **Default branch**: `main`

## Forge settings

- **repo-id**: `delivery-bot-hub` — used for `$HOME/.forge/worktrees/<repo-id>/`. Never derive it from the cwd.
- **Worktrees**: enabled (Mode A). Each worktree is its own compose project (the folder name), so tests run in parallel; only one stack
  at a time may `up` with the published ports.

## House rules

1. **No code without a plan.** For any change touching more than one file or more than a single function, run `/forge-brainstorm` then
   `/forge-research` and `/forge-plan` before writing code. Single-file trivial edits (typos, doc fixes) are exempt.
2. **State lives in `.forge/sessions/<id>/`**, never in chat. If you can't find a session's plan on disk, it doesn't exist.
3. **Tasks declare their files.** Every task in a plan lists the files it intends to modify. Editing a file not in its `Files` is a boundary
   violation.
4. **Parallel batches do not share files.** The validator refuses any plan where two tasks in the same parallel batch touch the same file.
5. **Reviewer gates before merge.** A task cannot be integrated into the session branch until the reviewer agent (or a human) approves it.
   What only a human can check (UI look, a run against the sim or the real robot) is collected under `## Manual checks` in `status.md` and
   done before the PR.
6. **Conventional commits.** Every commit message follows `type(scope): subject`; Forge tasks append `(forge: <session>/<task-id>)`. No
   `Co-Authored-By` trailer.

## FORGE workflow at a glance

| Phase      | Command             | Writes                                      | Reads                      |
| ---------- | ------------------- | ------------------------------------------- | -------------------------- |
| Brainstorm | `/forge-brainstorm` | `.forge/sessions/<id>/brainstorm.md`        | repo context               |
| Research   | `/forge-research`   | `.forge/sessions/<id>/research.md`          | brainstorm.md, repo        |
| Plan       | `/forge-plan`       | `.forge/sessions/<id>/plan.md`              | brainstorm.md, research.md |
| Validate   | `/forge-validate`   | `.forge/sessions/<id>/validation.md`        | plan.md                    |
| Execute    | `/forge-execute`    | code, then `.forge/sessions/<id>/status.md` | plan.md, validation.md     |
| Status     | `/forge-status`     | nothing (read-only)                         | all sessions               |
| Diff       | `/forge-diff`       | nothing (read-only)                         | git, plan.md               |
| Abort      | `/forge-abort`      | `.forge/sessions/<id>/aborted.md`           | plan.md                    |

Normative contract: `.forge/workflows/README.md`. Phase guidance: `.claude/rules/forge-workflow.md`.

## Agents

- **`forge-architect`** — plans only, never writes code.
- **`forge-implementer`** — implements one task at a time, never replans.
- **`forge-reviewer`** — reviews tasks, never edits code.

## When to break the workflow

- **Single-file trivial edits.** Just do it.
- **Emergencies.** Hotfix first, retrospective in a session afterward.
- **Spikes.** Throwaway exploratory code in a `spike/<name>` branch is fine; just don't merge the spike into the trunk.
