# contracts/

Copies of the interfaces the hub depends on, pinned to a `delivery_bot_core` version:

- the robot agent's OpenAPI spec (`agent-openapi.json`),
- the mission JSON schema used by the core's mission manager,
- the map bundle manifest schema.

None exist yet: the robot agent is a planned card in delivery_bot_core. When they land, copy them here together with the core commit
they come from (`CORE_VERSION`), and change them only when that pin changes.
