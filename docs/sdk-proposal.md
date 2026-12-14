# Hardware SDK (PROPOSAL, not live)
Mirror verbs, our own code: stand / balance / damp / set_velocity / set_joints / trajectory / get_state (pos/vel/current/temp), preflight (IDs, temp, battery guards), safety arbiter shared by MCP/Drive/gamepad, E-stop, telemetry 10Hz. MCP tool names stay; backend swaps sim bridge → hardware SDK, sim_* kept as emulator. Today MCP is SIM only.
