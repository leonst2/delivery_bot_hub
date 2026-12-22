# delivery_bot_hub

A web app for operating the delivery_bot on the local network. Add a robot (the real one or the Unity sim), see whether it is healthy,
pick a map from the library, upload it to the robot and activate it, plan a mission on that map and watch it run. Today each of these steps
needs Docker commands, `ros2` calls or the Unity editor.

**Status:** skeleton. The compose stack starts, the backend answers `/api/health`, and the UI is a placeholder. Everything below
*Planned features* is the concept for the MVP and later phases.

Related repositories:

- [delivery_bot_core](https://github.com/leonst2/delivery_bot_core): the ROS 2 navigation stack. It hosts the **robot agent** that this hub
  talks to (planned).
- [delivery_bot_sim](https://github.com/leonst2/delivery_bot_sim): the Unity simulation. It produces the maps (OSM import and chunked
  occupancy export) and runs the sim robot.

## Architecture

```
Browser (web UI)
    │  HTTP + WebSocket (same origin)
    ▼
web (nginx)  ──/api, /ws──▶  backend (FastAPI)  ──▶  db (PostgreSQL)
                                  │                    storage (map bundles, recordings)
                                  │  HTTPS + WebSocket, one connection per robot
                                  ▼
                     delivery_bot_agent (in delivery_bot_core, on the robot or in the sim's ROS container)
                                  │  local ROS 2
                                  ▼
                     /load_map, /mission/start|cancel|state, /health, /safety/state, /grid_step/state, pose
```

- **The hub never speaks ROS.** ROS 2 discovery across Wi-Fi is fragile, and the hub should run on any laptop without a ROS install. The
  robot agent offers a small versioned HTTPS + WebSocket API and translates it to local ROS 2 calls. The Unity sim gets the same agent in
  its ROS container, so the hub sees the sim as one more robot (`kind: sim`).
- **One robot first, several later.** The UI starts with one robot, but every route (`/api/robots/{robot_id}/…`), record and live message is
  keyed by `robot_id`, and each robot gets its own client in the backend.
- **Local network first.** Robots are added by address and a pairing token. Internet access (VPN) can come later without changing the API.

## Planned features

### Robot connection

- Add a robot by address and pairing token. Status card: online state, core version, image tag, loaded map, mission state, safety and
  health.

### Map library

- A map bundle is the sim's chunked export (`map.yaml`, `chunks/`, `coarse.*`, `zones/`) plus a `manifest.json`: name, version, content
  hash (SHA-256 per file and for the bundle), source area and OSM snapshot time, export settings, minimum core version and the ODbL
  attribution.
- Import from `delivery_bot_core`'s `maps/` folder, from the sim's `Build/maps/<name>` or as a zip.
- Preview with occupancy and zone layers, start and goal locations, and the export warnings.
- Diff between two versions of a map: changed chunks and cell changes (Free / Occupied / Unknown).
- Upload to the robot: resumable and streamed. The agent checks every hash and stores the bundle next to the active one. It then switches
  over in one step and calls `/load_map`. The previous version stays for a rollback. Activation is refused while a mission runs.

### Missions

- Click start, goal and intermediate points on the map. The UI checks right away that every point is in an allowed zone and in the same
  connected area.
- The hub builds the mission JSON in the core's strict format and sends it through the agent. Live pose, planned path and grid step on the
  map; cancel goes to the core's mission manager.
- Saved mission templates that run on the sim or on the real robot.

### Monitoring and diagnostics (later)

- Dashboard and event timeline (mission started, re-plan, safety stop, map loaded).
- Rosbag (MCAP) recording on request or after a safety stop, downloaded with the map and core version attached.

### Operations (later)

- Parameter sets with a diff against the defaults, software updates by image tag with rollback, several robots on one map, users and roles.

## Safety

- The hub never steers the robot. Every command goes through the core's mission manager, so all safety layers on the robot stay in place.
- The stop button cancels the mission. It is not a hardware emergency stop, and the UI says so.
- A robot only accepts a hub it has been paired with. Robot tokens stay in the backend and never reach the browser.

## UI style

The UI follows a "Control Room" direction: a dark, calm surface with one accent colour, built for reading status at a glance. The style was
chosen on a design canvas and is implemented as plain CSS in `web/public/`.

- `css/tokens.css` holds the design tokens, `css/base.css` the base styles and components, `css/fonts.css` the `@font-face` rules.
- Colours are named by role (ground, surface, line, accent, ok, warn, stop). No stylesheet outside `tokens.css` holds a literal colour.
- Every state carries a text label next to its colour (the `.status` component), so no state is told apart by colour alone.
- The stop button is a mission cancel. It is styled as such and its label contains "cancel"; it is not an emergency stop.
- Wherever a map is shown, the ODbL attribution line (`.map-attribution`) is shown with it.
- Inter and JetBrains Mono are self-hosted in `fonts/` under the SIL OFL 1.1, with their licences next to them, so the UI works offline.
  Inter is the upstream 4.1 `InterVariable.woff2`. The JetBrains Mono woff2 was converted locally from the upstream variable TTF (2.304).

## Running the skeleton

```bash
cp .env.example .env            # set POSTGRES_PASSWORD
docker compose up -d --build
open http://localhost:8080      # placeholder UI; API docs at /api/docs
docker compose run --rm backend pytest
docker compose down             # named volumes keep the database and the stored maps
```

| Service | Image | Purpose |
| --- | --- | --- |
| `web` | nginx | serves the UI on `:8080`, proxies `/api` and `/ws` to the backend |
| `backend` | Python 3.12 + FastAPI | API, robot clients, map library |
| `db` | PostgreSQL 16 | robots, maps, deployments, missions, events |
| `storage` | S3-compatible (to be chosen) | map bundles and recordings; until then the `map-data` volume |

## Map data

Maps derived from OpenStreetMap are licensed under the ODbL: © OpenStreetMap contributors. The hub shows the attribution from each map's
manifest wherever the map is displayed.
