# Superintelligence Beauty Robot

**Super Intelligent Beauty (SI-01)**: a browser drive app and an interactive teardown with a full build guide, in one site.

**Live:** https://izzosol.github.io/superintelligence-beauty-robot/ · made by Izzo ([@IzzoSol](https://x.com/IzzoSol))

- **Drive**: drive SI-01 around the floor (WASD / arrows / on-screen pad), pose her, program keyframes, type commands, kick a physics ball. A kinematic simulation: no hardware is connected.
- **Teardown**: exploded 3D viewer with every part, and the **Build It** guide: joints, assembly order, dimensions, recommended parts and the six open decisions.
- **MCP / API**: public JSON data and an MCP server that lets any agent read the build data and drive the live sim.

## Docs
- [Build it: open decisions](docs/build-it.md)
- [Recommended parts](docs/parts.md) (no prices; two items pending supplier quote)
- [Joints (32 DOF)](docs/joints.md)
- [Gait, kick, velocity caps, dead-man](docs/gait.md)
- [MCP server and API](docs/mcp.md)

## Develop
```bash
npm install
npm run dev     # http://localhost:5173/superintelligence-beauty-robot/
npm run build   # static site in dist/, deployed to GitHub Pages by .github/workflows/pages.yml
```

## License
Apache-2.0. Copyright 2026 Israel Hicks (IzzoSol). See [LICENSE](LICENSE) and [NOTICE](NOTICE).

CA: F5eymT86pT8TEV81WbNviTX9RgyNTJ4jausUgfnipump
