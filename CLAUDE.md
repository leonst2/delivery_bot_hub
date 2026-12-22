# CLAUDE.md

@AGENTS.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**delivery_bot_hub** is a web app for operating the delivery_bot on the local network: robot registry, map library with upload and
activation on the robot, missions and live status. README.md has the concept and the architecture diagram. Read it first and don't
duplicate it here.

**Status:** skeleton only (compose stack, health endpoint, placeholder UI). The MVP is planned through FORGE sessions; the robot agent
is a card in delivery_bot_core and doesn't exist yet.

## FORGE workflow (Claude Code adapter)

`AGENTS.md` (imported above) has the project context, the Forge settings and the house rules. This section only maps the harness-neutral
contract (`.forge/workflows/README.md`) to Claude Code. It must not redefine phases, task schema or safety rules.

- **Commands**: `.claude/commands/forge-*.md` → `/forge-brainstorm <topic|#issue>`, `/forge-research <id>`, `/forge-plan <id>`,
  `/forge-validate <id>`, `/forge-execute <id>`, `/forge-status`, `/forge-diff <id>`, `/forge-abort <id>`.
- **Subagents**: `.claude/agents/forge-architect.md`, `forge-implementer.md`, `forge-reviewer.md`.
- **Rules**: `.claude/rules/forge-workflow.md` (always loaded) and `.claude/rules/forge-plans.md` (loaded for `.forge/**`).
- **Permissions** (`.claude/settings.json`): push, PR creation/merge and PR/issue comments always ask; read-only checks are allowed.
- **GitHub**: a `/forge-brainstorm` topic may be an issue reference like `#42`: read the issue first and prefix the session id with
  the number (`42-map-upload`).

## Commands

```bash
cp .env.example .env                      # once; never commit .env
docker compose build
docker compose up -d                      # UI http://localhost:8080, API docs http://localhost:8080/api/docs
docker compose run --rm --build backend pytest
docker compose run --rm --build backend pytest tests/test_health.py::test_health_reports_ok_and_version   # one test
docker compose run --rm --build backend ruff check .
docker compose run --rm --build backend ruff format --check .
docker compose logs -f backend
docker compose down                       # named volumes keep the database and the stored maps
```

- **The backend image bakes in the code** (`backend/Dockerfile` copies `app/` and `tests/`; there is no bind mount), so `run`
  without `--build` tests the last built image, not your edits. `web/public/` is bind-mounted read-only: UI changes show on reload,
  no build step.
- `docker compose run backend …` needs `POSTGRES_PASSWORD` in `.env` and starts `db` (`depends_on`), even for tests that don't use it.
- Backend routes must live under `/api/…` or `/ws/…`: nginx (`web/nginx.conf`) proxies only those prefixes and sends everything else
  to the static UI. It also streams uploads without a size limit; keep that when touching the proxy.

## Architecture rules

- **The hub never speaks ROS.** Robot access goes only through the robot agent's versioned HTTPS + WebSocket API. The agent lives in
  `delivery_bot_core` (it runs on the robot and in the sim's ROS container and follows the core's package rules). Its OpenAPI spec and
  the mission / map manifest schemas are copied into `contracts/` pinned to a core version; change them only together with that core
  version.
- **Several robots from the start.** The first UI shows one robot, but every route (`/api/robots/{robot_id}/…`), model, WebSocket
  message and UI state is keyed by `robot_id`. One `RobotClient` per robot in a registry; no global "current robot".
- **Maps live in the library, not on a robot.** A map bundle is the sim's chunked export plus `manifest.json`, stored by content hash
  (SHA-256). Deployments (which bundle is on which robot) are separate records. Bundles are streamed (augsburg_large is ~1.4 GB), never
  read fully into memory. An upload is verified on the robot before it is activated; activation is refused while a mission runs.
- **No direct driving.** The hub sends missions to the core's mission manager and cancels them there; it never sends drive commands,
  so every safety layer on the robot stays in place. The UI's stop button is a mission cancel, not a hardware emergency stop.
- **Robot tokens stay in the backend.** The browser only talks to the hub (`web` proxies `/api` and `/ws`), never to a robot.
- **OSM-derived maps are ODbL.** Keep the attribution from the map manifest visible wherever a map is shown.

## Gotchas

- **Docker Desktop on macOS:** containers can reach robots on the LAN, but multicast (mDNS discovery) doesn't cross the Docker Desktop VM.
  Robots are added by address and pairing token. The Unity sim's ROS container uses host networking, so its agent is reachable from the
  backend container at `host.docker.internal:<agent port>`.
- **Storage service:** the S3-compatible file storage container is not chosen yet (check the license and image status of the candidates
  first). The backend only uses a small `MapStore` interface, so tests and early development can use a local folder.

## Conventions

- Python: type hints on public functions, Pydantic models for API I/O, SQLAlchemy 2 style, named constants with units.
- Map coordinates follow delivery_bot_core's `map` frame (FLU, metres).
