#!/usr/bin/env python3
"""Generate public/api/joints.csv from joints.json + the assembly ID map.

Super Intelligence Beauty (SI-01). Character created by Tetsuo
(@tetsuoai); AgenC (@a_g_e_n_c). Mic is out: no microphone anywhere.
Likeness is priority #1; this table carries no geometry.

One row per DOF (32), in actuator-ID order: joint name, group, side,
scene axis, sign, motion, limits (deg + rad) and limit_source from
public/api/joints.json, merged with the recommended actuator and bus
from the ID map in docs/assembly.md. Ankle limits come from the CAD
sheet; every other limit is a placeholder, not validated on hardware.
CAN bitrate and final ID values are TBD (docs/assembly.md) -- the `id`
column is the labelling order, not a frozen bus address. Regenerate
after any joint or ID-map change; --check fails if the committed CSV
is stale. tools/validate_api.py section 22 cross-checks the result.

Reference pattern only (licence: do not copy): Asimov docs
https://docs.asimov.inc (CERN-OHL-S-2.0 hardware / GPL-2.0 software).
This repo: Apache-2.0. Nothing here is copied from it.

Usage: python3 tools/generate_joints_csv.py [--check]
"""
import csv
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "api" / "joints.csv"
FIELDS = ["id", "joint", "group", "side", "axis", "sign", "motion",
          "min_deg", "max_deg", "min_rad", "max_rad", "limit_source",
          "actuator_recommended", "bus"]


def render():
    doc = json.loads((ROOT / "public/api/joints.json").read_text())
    assembly = (ROOT / "docs/assembly.md").read_text()
    id_map = {}
    for num, joint, actuator, bus in re.findall(
            r"^\|\s*(\d+)\s*\|\s*([A-Za-z_]+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|",
            assembly, re.M):
        id_map[joint] = (int(num), actuator.strip(), bus.strip())
    rows = []
    for group in doc["groups"]:
        for dof in group["dofs"]:
            num, actuator, bus = id_map[dof["name"]]
            rows.append({
                "id": num, "joint": dof["name"], "group": group["group"],
                "side": group["side"], "axis": dof["axis"],
                "sign": dof["sign"], "motion": dof["motion"],
                "min_deg": dof["min_deg"], "max_deg": dof["max_deg"],
                "min_rad": dof["min_rad"], "max_rad": dof["max_rad"],
                "limit_source": dof["limit_source"],
                "actuator_recommended": actuator, "bus": bus,
            })
    rows.sort(key=lambda r: r["id"])
    if [r["id"] for r in rows] != list(range(1, len(rows) + 1)):
        raise SystemExit("assembly ID map is not numbered 1..N")
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def main():
    text = render()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text() != text:
            print("FAIL  public/api/joints.csv is stale; "
                  "run python3 tools/generate_joints_csv.py")
            return 1
        print("PASS  public/api/joints.csv matches joints.json + assembly ID map")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} ({text.count(chr(10)) - 1} joint rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
