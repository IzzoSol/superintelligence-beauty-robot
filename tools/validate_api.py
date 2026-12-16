#!/usr/bin/env python3
"""Cross-check SI-01's published build data for internal drift.

Super Intelligence Beauty (SI-01). Character created by Tetsuo
(@tetsuoai); AgenC (@a_g_e_n_c). Mic is out: no microphone anywhere.

The same facts are published in several places (public/api JSON for the
site, mcp/data copies for the MCP server, generated URDF/MJCF skeletons,
the assembly actuator-ID map, and the priced parts.csv). This script
fails if any copy disagrees with the source of truth, so a builder never
orders or wires from a stale table. It checks consistency only -- it
does not validate placeholder limits, prices, or hardware behaviour.

Usage: python3 tools/validate_api.py   (exit 0 = all checks pass)
"""
import csv
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILURES = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  -- {detail}" if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def load_json(rel):
    return json.loads((ROOT / rel).read_text())


# --- 1. public/api and mcp/data copies must be identical -------------------
for name in ["joints.json", "parts.json", "decisions.json", "gait.json", "state-schema.json", "session-log-schema.json", "actuator-map.json", "calibration.json", "power-budget.json"]:
    check(f"copy identical: {name}",
          load_json(f"public/api/{name}") == load_json(f"mcp/data/{name}"))

# --- 2. joints.json internal consistency ------------------------------------
joints_doc = load_json("public/api/joints.json")
dofs = [d for g in joints_doc["groups"] for d in g["dofs"]]
names = [d["name"] for d in dofs]
check("joints: dof count matches header", len(dofs) == joints_doc["dof"],
      f"{len(dofs)} dofs vs header {joints_doc['dof']}")
check("joints: names unique", len(set(names)) == len(names))
check("joints: min < max (deg)", all(d["min_deg"] < d["max_deg"] for d in dofs))
check("joints: rad matches deg", all(
    abs(d["min_rad"] - math.radians(d["min_deg"])) < 1e-3
    and abs(d["max_rad"] - math.radians(d["max_deg"])) < 1e-3 for d in dofs))
by_name = {d["name"]: d for d in dofs}
check("joints: sign is +1/-1 on every dof",
      all(d.get("sign") in (1, -1) for d in dofs))
check("joints: L/R roll+yaw signs mirrored, pitch/elbow/knee equal", all(
    by_name["R_" + n[2:]]["sign"] == (-d["sign"] if n.endswith(("_Roll", "_Yaw")) else d["sign"])
    for n, d in by_name.items() if n.startswith("L_")))
ankles = [d for d in dofs if "Ankle" in d["name"]]
check("joints: ankle limits labelled CAD-sheet, rest placeholder",
      all(d["limit_source"] != "placeholder" for d in ankles)
      and all(d["limit_source"] == "placeholder" for d in dofs if "Ankle" not in d["name"]),
      str([(d["name"], d["limit_source"]) for d in dofs
           if ("Ankle" in d["name"]) == (d["limit_source"] == "placeholder")]))

# --- 3. URDF skeleton agrees with joints.json --------------------------------
urdf = ET.parse(ROOT / "public/api/si01.urdf").getroot()
urdf_joints = {j.get("name"): j for j in urdf.iter("joint")}
check("urdf: joint set == joints.json", set(urdf_joints) == set(names),
      f"extra={set(urdf_joints) - set(names)} missing={set(names) - set(urdf_joints)}")
check("urdf: limits match joints.json (rad)", all(
    abs(float(urdf_joints[n].find("limit").get("lower")) - by_name[n]["min_rad"]) < 1e-3
    and abs(float(urdf_joints[n].find("limit").get("upper")) - by_name[n]["max_rad"]) < 1e-3
    for n in names if n in urdf_joints))
AXIS_URDF = {"x": (0, 1, 0), "y": (0, 0, 1), "z": (1, 0, 0)}
def axis_ok(vec, n):
    d = by_name[n]
    return tuple(int(c) for c in vec.split()) == tuple(d["sign"] * c for c in AXIS_URDF[d["axis"]])
check("urdf: axis vectors carry joints.json sign",
      all(axis_ok(urdf_joints[n].find("axis").get("xyz"), n) for n in names if n in urdf_joints))
links = {l.get("name") for l in urdf.iter("link")}
check("urdf: every parent/child link exists", all(
    j.find("parent").get("link") in links and j.find("child").get("link") in links
    for j in urdf_joints.values()))

# --- 4. MJCF skeleton agrees with joints.json --------------------------------
mjcf = ET.parse(ROOT / "public/api/si01.xml").getroot()
mjcf_joints = {j.get("name"): j for j in mjcf.iter("joint") if j.get("name")}
check("mjcf: joint set == joints.json", set(mjcf_joints) == set(names),
      f"extra={set(mjcf_joints) - set(names)} missing={set(names) - set(mjcf_joints)}")
def mjcf_range_ok(n):
    lo, hi = (float(v) for v in mjcf_joints[n].get("range").split())
    return abs(lo - by_name[n]["min_rad"]) < 1e-3 and abs(hi - by_name[n]["max_rad"]) < 1e-3
check("mjcf: ranges match joints.json (rad)",
      all(mjcf_range_ok(n) for n in names if n in mjcf_joints))
check("mjcf: axis vectors carry joints.json sign",
      all(axis_ok(mjcf_joints[n].get("axis"), n) for n in names if n in mjcf_joints))
urdf_links = {l.get("name"): l for l in urdf.iter("link")}
seg = {n: l for n, l in urdf_links.items() if l.find("collision") is not None}
check("urdf: segment links carry placeholder collision+inertia",
      len(seg) >= 14 and all(
          l.find("inertial") is not None
          and float(l.find("inertial/mass").get("value")) > 0
          for l in seg.values()),
      f"segments={sorted(seg)}")
mjcf_bodies = [b for b in mjcf.iter("body")]
check("mjcf: geom + inertial mass per body",
      len(mjcf_bodies) == 33 and all(
          b.find("geom") is not None and b.find("inertial") is not None
          and float(b.find("inertial").get("mass")) > 0
          for b in mjcf_bodies),
      f"bodies={len(mjcf_bodies)}")

actor = (["Waist_Yaw", "Waist_Pitch", "Waist_Roll"]
         + [f"{s}_{j}" for s in ("L", "R") for j in
            ("Hip_Pitch", "Hip_Roll", "Hip_Yaw", "Knee",
             "Ankle_Pitch", "Ankle_Roll")])
mjcf_sensors = {s.get("name"): s for s in mjcf.find("sensor")} \
    if mjcf.find("sensor") is not None else {}
check("mjcf: sensors == deployable actor set (15 joint pos/vel + torso IMU)",
      set(mjcf_sensors) == ({f"{n}_{k}" for n in actor for k in ("pos", "vel")}
                            | {"imu_gyro", "imu_accel", "imu_quat"})
      and all(mjcf_sensors[f"{n}_pos"].get("joint") == n
              and mjcf_sensors[f"{n}_vel"].get("joint") == n for n in actor),
      f"sensors={sorted(mjcf_sensors)}")
check("mjcf: no foot/contact/force sensors (none in BOM), IMU site in torso",
      not any(s.tag in ("touch", "force", "torque", "rangefinder")
              for s in mjcf_sensors.values())
      and any(site.get("name") == "imu_site"
              for b in mjcf.iter("body") if b.get("name") in ("torso", "torso_link")
              for site in b.iter("site")))

# --- 5. Assembly actuator-ID map covers exactly the 32 DOF -------------------
assembly = (ROOT / "docs/assembly.md").read_text()
rows = re.findall(r"^\|\s*(\d+)\s*\|\s*([A-Za-z_]+)\s*\|", assembly, re.M)
check("assembly: ID map rows numbered 1..32",
      [int(i) for i, _ in rows] == list(range(1, len(names) + 1)),
      f"got {[i for i, _ in rows]}")
check("assembly: ID map joint set == joints.json",
      {n for _, n in rows} == set(names),
      f"extra={ {n for _, n in rows} - set(names) } missing={set(names) - {n for _, n in rows}}")

# --- 6. parts.csv arithmetic + provenance ------------------------------------
with open(ROOT / "public/api/parts.csv", newline="") as f:
    parts = list(csv.DictReader(f))
check("parts.csv: rows present", len(parts) > 0, f"{len(parts)} rows")
def money(v):
    try:
        return float(str(v).replace("$", "").replace(",", ""))
    except ValueError:
        return None
check("parts.csv: qty numeric + status present on every row",
      all(money(r["qty"]) is not None and r["status"].strip() for r in parts))
check("parts.csv: no microphone line item",
      not any("microphone" in (r["part"] + r["subsystem"]).lower() for r in parts))

# --- 7. fabrication manifest honesty ------------------------------------------
with open(ROOT / "public/api/fabrication-manifest.csv", newline="") as f:
    fab = list(csv.DictReader(f))
check("fabrication-manifest.csv: rows present", len(fab) > 0, f"{len(fab)} rows")
check("fabrication-manifest.csv: cad_file empty or real path (no fake CAD)",
      all(not r["cad_file"].strip() or (ROOT / r["cad_file"].strip()).exists() for r in fab),
      str([r["cad_file"] for r in fab if r["cad_file"].strip()]))

# --- 8. Credits present, mic out ----------------------------------------------
readme = (ROOT / "README.md").read_text()
check("credits: Tetsuo @tetsuoai + AgenC @a_g_e_n_c in README",
      "@tetsuoai" in readme and "@a_g_e_n_c" in readme)

# --- 9. llms.txt agent index + harness/tools docs ---------------------------
llms = (ROOT / "public/llms.txt").read_text() if (ROOT / "public/llms.txt").exists() else ""
check("llms.txt: exists with credits + mic-out + SIM/PROPOSAL labels",
      "@tetsuoai" in llms and "@a_g_e_n_c" in llms
      and "Mic is out" in llms and "SIM" in llms and "PROPOSAL" in llms)
for doc in ["docs/electrical-harness.md", "docs/tools.md"]:
    text = (ROOT / doc).read_text() if (ROOT / doc).exists() else ""
    check(f"{doc}: exists, PROPOSAL-labelled, credits, mic out",
          "PROPOSAL" in text and "@tetsuoai" in text and "@a_g_e_n_c" in text
          and "Mic is" in text)
check("README links electrical-harness + tools + llms.txt",
      "docs/electrical-harness.md" in readme and "docs/tools.md" in readme
      and "public/llms.txt" in readme)

# --- 10. troubleshooting doc -------------------------------------------------
ts = (ROOT / "docs/troubleshooting.md").read_text() if (ROOT / "docs/troubleshooting.md").exists() else ""
check("docs/troubleshooting.md: exists, PROPOSAL-labelled, credits, mic out",
      "PROPOSAL" in ts and "@tetsuoai" in ts and "@a_g_e_n_c" in ts and "Mic is out" in ts)
check("README + llms.txt link troubleshooting",
      "docs/troubleshooting.md" in readme and "docs/troubleshooting.md" in llms)

# --- 11. protocol / security / contributing ----------------------------------
for doc in ["docs/protocol.md", "SECURITY.md", "CONTRIBUTING.md"]:
    text = (ROOT / doc).read_text() if (ROOT / doc).exists() else ""
    check(f"{doc}: exists, labelled, credits, mic out",
          ("SIM" in text or "PROPOSAL" in text) and "@tetsuoai" in text
          and "@a_g_e_n_c" in text and "Mic is out" in text)
check("README + llms.txt link protocol/security/contributing",
      all(s in readme and s in llms for s in
          ["docs/protocol.md", "SECURITY.md", "CONTRIBUTING.md"]))
bridge = (ROOT / "mcp/src/bridge.ts").read_text()
check("bridge origin allowlist present",
      "originAllowed" in bridge and "izzosol" in bridge and "1008" in bridge)

# --- 12. SDK examples --------------------------------------------------------
ex_doc = (ROOT / "docs/sdk-examples.md").read_text() if (ROOT / "docs/sdk-examples.md").exists() else ""
check("docs/sdk-examples.md: exists, SIM-labelled, credits, mic out",
      "SIM" in ex_doc and "@tetsuoai" in ex_doc and "@a_g_e_n_c" in ex_doc and "Mic is out" in ex_doc)
check("README + llms.txt link sdk-examples",
      "docs/sdk-examples.md" in readme and "docs/sdk-examples.md" in llms)
data_ex = (ROOT / "mcp/examples/data-and-preflight.mjs").read_text() if (ROOT / "mcp/examples/data-and-preflight.mjs").exists() else ""
check("example data-and-preflight: credits, mic out, sends no motion tool",
      "@tetsuoai" in data_ex and "Mic is out" in data_ex
      and not any(f"name: '{m}'" in data_ex for m in
                  ["set_velocity", "set_mode", "set_joints", "sim_start", "kick"]))
drive_ex = (ROOT / "mcp/examples/drive-sim.mjs").read_text() if (ROOT / "mcp/examples/drive-sim.mjs").exists() else ""
check("example drive-sim: opt-in flag, preflight first, bounded drive, stop",
      "--i-opened-drive-bridge" in drive_ex and "preflight" in drive_ex
      and "duration_ms" in drive_ex and "name: 'stop'" in drive_ex
      and drive_ex.index("preflight") < drive_ex.index("name: 'set_velocity'"))

# --- 13. build paths + status table ------------------------------------------
bp = (ROOT / "docs/build-paths.md").read_text() if (ROOT / "docs/build-paths.md").exists() else ""
check("docs/build-paths.md: self-source/no-kit, status labels, credits, mic out",
      "self-source" in bp and "no kit" in bp and "LIVE" in bp and "SIM" in bp
      and "PROPOSAL" in bp and "@tetsuoai" in bp and "@a_g_e_n_c" in bp
      and "Mic is out" in bp)
check("README + llms.txt link build-paths",
      "docs/build-paths.md" in readme and "docs/build-paths.md" in llms)

# --- 14. battery + compute bring-up gates ------------------------------------
bc = (ROOT / "docs/battery-compute-bringup.md").read_text() if (ROOT / "docs/battery-compute-bringup.md").exists() else ""
check("docs/battery-compute-bringup.md: fit gate, TBDs, credits, mic out, PROPOSAL",
      "Fit gate" in bc and "TBD" in bc and "PROPOSAL" in bc
      and "@tetsuoai" in bc and "@a_g_e_n_c" in bc and "Mic is out" in bc
      and "13S6P" in bc and "Jetson Orin Nano Super" in bc)
check("README + llms.txt link battery-compute-bringup",
      "docs/battery-compute-bringup.md" in readme and "docs/battery-compute-bringup.md" in llms)

# --- 15. agent skill folder --------------------------------------------------
sk = (ROOT / "skills/si01-robot/SKILL.md").read_text() if (ROOT / "skills/si01-robot/SKILL.md").exists() else ""
check("skills/si01-robot/SKILL.md: frontmatter, labels, credits, mic out",
      sk.startswith("---\nname: si01-robot") and "SIM" in sk and "PROPOSAL" in sk
      and "@tetsuoai" in sk and "@a_g_e_n_c" in sk and "Mic is out" in sk)
check("skill: preflight before mode order, caps, stop",
      "preflight" in sk and "damp` -> `stand` -> `balance" in sk
      and "0.4 m/s" in sk and "0.8 rad/s" in sk and "`stop`" in sk
      and sk.index("preflight") < sk.index("set_mode"))
check("README + llms.txt link agent skill",
      "skills/si01-robot/SKILL.md" in readme and "skills/si01-robot/SKILL.md" in llms)

# --- 16. per-module verification gates ---------------------------------------
mv = (ROOT / "docs/module-verification.md").read_text() if (ROOT / "docs/module-verification.md").exists() else ""
check("docs/module-verification.md: gates A-E, credits, mic out, PROPOSAL",
      all(f"Gate {g}" in mv for g in "ABCDE") and "PROPOSAL" in mv
      and "@tetsuoai" in mv and "@a_g_e_n_c" in mv and "Mic is out" in mv)
check("module gates: recorded pass, fail stops, weigh, likeness, TBD honesty",
      "Pass is recorded" in mv and "Fail stops" in mv and "Weigh every module" in mv
      and "Likeness" in mv and "TBD means unknown" in mv)
check("README + llms.txt + assembly link module-verification",
      "docs/module-verification.md" in readme
      and "docs/module-verification.md" in llms
      and "module-verification.md" in (ROOT / "docs/assembly.md").read_text())


# --- 17. testing doc + teardown mic-out --------------------------------------
td_doc = (ROOT / "docs/testing.md").read_text() if (ROOT / "docs/testing.md").exists() else ""
check("docs/testing.md: gates 0-4, labels, credits, mic out",
      all(f"Gate {g}" in td_doc for g in range(5)) and "PROPOSAL" in td_doc
      and "SIM" in td_doc and "@tetsuoai" in td_doc and "@a_g_e_n_c" in td_doc
      and "no microphone" in td_doc.lower())
check("testing doc: stop conditions, dead-man, cross-links, validator named",
      "Stop conditions" in td_doc and "dead-man" in td_doc
      and "module-verification.md" in td_doc and "safety-bringup.md" in td_doc
      and "tools/validate_api.py" in td_doc)
check("README + llms.txt link testing",
      "docs/testing.md" in readme and "docs/testing.md" in llms)
teardown = (ROOT / "public/teardown/index.html").read_text()
check("teardown: 234 modelled, no mic model/parts/prop, credits",
      "234 PARTS" in teardown and "INMP441" not in teardown
      and "buildMic" not in teardown
      and "and the microphone prop" not in teardown  # historical excluded mention ok
      and "@tetsuoai" in teardown and "@a_g_e_n_c" in teardown)
check("llms.txt teardown count matches 234 (not stale 240)",
      "234 parts modeled" in llms and "240 design-sheet" not in llms)

# --- 18. maintenance + repair doc --------------------------------------------
mr = (ROOT / "docs/maintenance-repair.md").read_text() if (ROOT / "docs/maintenance-repair.md").exists() else ""
check("docs/maintenance-repair.md: PROPOSAL, credits, mic out, TBD honesty",
      "PROPOSAL" in mr and "@tetsuoai" in mr and "@a_g_e_n_c" in mr
      and "Mic is out" in mr and "TBD" in mr)
check("maintenance: swap modules, quarantine, spares match parts list, log",
      "swap" in mr.lower() and "Quarantine" in mr and "AK80-6" in mr
      and "AK45-10" in mr and "ST3215" in mr and "BNO085" in mr
      and "Repair log fields" in mr and "safety-bringup.md" in mr)
check("README + llms.txt link maintenance-repair",
      "docs/maintenance-repair.md" in readme and "docs/maintenance-repair.md" in llms)

# --- 19. telemetry / session-log format ---------------------------------------
tl = (ROOT / "docs/telemetry-logging.md").read_text() if (ROOT / "docs/telemetry-logging.md").exists() else ""
check("docs/telemetry-logging.md: PROPOSAL, credits, mic out, TBD honesty",
      "PROPOSAL" in tl and "@tetsuoai" in tl and "@a_g_e_n_c" in tl
      and "Mic is out" in tl and "TBD" in tl)
check("telemetry: JSONL records, monotonic t_ms, null-not-zero, no-footer rule",
      all(k in tl for k in ["header", "sample", "event", "footer"])
      and "monotonic" in tl and "never `0`" in tl and "no footer" in tl
      and "session-log-schema.json" in tl and "safety-bringup.md" in tl)
sls = load_json("public/api/session-log-schema.json")
check("session-log schema: 4 record types, per-type required, no extra props",
      sls["properties"]["type"]["enum"] == ["header", "sample", "event", "footer"]
      and len(sls["allOf"]) == 4 and sls["additionalProperties"] is False
      and set(sls["required"]) == {"type", "t_ms", "simulation"})
check("session-log schema: no audio/pose/contact channels, nullables present",
      not any(k in sls["properties"] for k in ["audio", "pose", "base_velocity", "foot_contact"])
      and sls["properties"]["imu"]["type"] == ["object", "null"]
      and "null" in sls["properties"]["joints"]["additionalProperties"]["properties"]["temp_c"]["type"])
check("README + llms.txt link telemetry-logging",
      "docs/telemetry-logging.md" in readme and "docs/telemetry-logging.md" in llms)

# --- 20. mass budget arithmetic agrees across build-it / parts / decisions ---
bi = (ROOT / "docs/build-it.md").read_text()
pt = (ROOT / "docs/parts.md").read_text()
dc = (ROOT / "docs/decisions.md").read_text()
cats = [10.9, 4.0, 7.5, 3.3, 2.9]  # actuators, battery, structure, bearings, shells/face
check("mass: five categories sum to ~28.6 kg, +~3.4 unallocated = ~32 kg",
      abs(sum(cats) - 28.6) < 0.05 and abs(sum(cats) + 3.4 - 32.0) < 0.05)
check("mass: build-it/parts/decisions all state 28.6 + 3.4 unallocated, no per-part masses",
      all("28.6" in t and "3.4" in t and "unallocated" in t for t in (bi, pt, dc))
      and "No per-part masses are listed" in bi
      and "from their listed per-part masses" not in bi)

# --- 21. ankle sheet values, L/R mirror limits, forbidden-name scan --------
# Ankle limits are the only CAD-sheet-sourced ones (dorsiflexion 20,
# plantarflexion 45, inversion/eversion +-20); pin the exact values so a
# placeholder edit cannot silently replace sheet data. Mirror pairs must
# share limits (signs already checked in section 2). The character/repo
# rules bar one name from public text; scan README, CHANGELOG, docs,
# tools and skills for it (pattern built dynamically so this file does
# not itself trip the scan).
check("joints: ankle pitch sheet values -45..20, roll -20..20 (both sides)",
      all((by_name[f"{s}_Ankle_Pitch"]["min_deg"],
           by_name[f"{s}_Ankle_Pitch"]["max_deg"]) == (-45, 20)
          and (by_name[f"{s}_Ankle_Roll"]["min_deg"],
               by_name[f"{s}_Ankle_Roll"]["max_deg"]) == (-20, 20)
          for s in "LR"))
mirror_bad = [n for n in by_name if n.startswith("L_")
              and (by_name[n]["min_deg"], by_name[n]["max_deg"])
              != (by_name["R_" + n[2:]]["min_deg"],
                  by_name["R_" + n[2:]]["max_deg"])]
check("joints: L/R mirror pairs share limits", not mirror_bad,
      str(mirror_bad))
scanned = [ROOT / "README.md", ROOT / "CHANGELOG.md",
           *sorted((ROOT / "docs").rglob("*.md")),
           *sorted((ROOT / "tools").glob("*.py")),
           *sorted((ROOT / "skills").rglob("*.md"))]
hits = [str(p.relative_to(ROOT)) for p in scanned
        if p.exists()
        and re.search(r"\b" + "mu" + "se" + r"\b", p.read_text(), re.I)]
check("repo text: no forbidden-name mention in README/CHANGELOG/docs/tools/skills",
      not hits, str(hits))

# --- 22. joints.csv agrees with joints.json + assembly ID map --------------
# Generated by tools/generate_joints_csv.py; a builder wiring from the
# spreadsheet must see the same IDs, signs, limits, actuators and buses
# as the JSON table and docs/assembly.md. Consistency only.
jcsv_path = ROOT / "public/api/joints.csv"
jrows = list(csv.DictReader(jcsv_path.open())) if jcsv_path.exists() else []
check("joints.csv: 32 rows, ids 1..32 in joints.json order",
      len(jrows) == 32
      and [int(r["id"]) for r in jrows] == list(range(1, 33))
      and [r["joint"] for r in jrows] == names)
check("joints.csv: axis/sign/limits/limit_source match joints.json",
      all(r["axis"] == by_name[r["joint"]]["axis"]
          and int(r["sign"]) == by_name[r["joint"]]["sign"]
          and float(r["min_deg"]) == by_name[r["joint"]]["min_deg"]
          and float(r["max_deg"]) == by_name[r["joint"]]["max_deg"]
          and r["limit_source"] == by_name[r["joint"]]["limit_source"]
          for r in jrows))
id_map = {j: (a.strip(), b.strip()) for _, j, a, b in re.findall(
    r"^\|\s*(\d+)\s*\|\s*([A-Za-z_]+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|",
    assembly, re.M)}
check("joints.csv: actuator + bus match assembly ID map",
      all((r["actuator_recommended"], r["bus"]) == id_map[r["joint"]]
          for r in jrows))
check("README + llms.txt + joints.md link joints.csv",
      "joints.csv" in readme and "joints.csv" in llms
      and "joints.csv" in (ROOT / "docs/joints.md").read_text())

# --- 23. actuator-map agrees with assembly map + joints + parts -----------
# Generated by tools/generate_actuator_map.py. label_id must stay the
# assembly labelling order (one ID system, not two); proposed bus IDs
# must be unique and sequential per bus; rails must match the power
# tree (a 24 V AK45 on the 48 V rail is a destroyed actuator).
amap = load_json("public/api/actuator-map.json")
entries = amap.get("map", [])
check("actuator-map: PROPOSAL, 32 entries, label_ids 1..32 in joints order",
      amap.get("status") == "PROPOSAL" and amap.get("dof") == 32
      and [e["label_id"] for e in entries] == list(range(1, 33))
      and [e["joint"] for e in entries] == names)
check("actuator-map: actuator matches assembly ID map, bus branch matches",
      all(e["actuator_recommended"] == id_map[e["joint"]][0]
          and id_map[e["joint"]][1].startswith(e["bus"]) for e in entries))
bus_counts = {}
for e in entries:
    bus_counts.setdefault(e["bus"], []).append(e["bus_id_proposed"])
check("actuator-map: buses CAN-A 15 / CAN-B 11 / TTL 6, bus IDs 1..n unique",
      {k: len(v) for k, v in bus_counts.items()}
      == {"CAN-A": 15, "CAN-B": 11, "TTL servo bus": 6}
      and all(sorted(v) == list(range(1, len(v) + 1))
              for v in bus_counts.values())
      and {k: v["joints"] for k, v in amap["buses"].items()}
      == {k: len(v) for k, v in bus_counts.items()})
rails = {"AK80-6": 48, "AK70-10": 48, "AK60-6": 48, "AK45-10": 24,
         "ST3215": 12}
act_counts = {}
for e in entries:
    act_counts[e["actuator_recommended"]] = \
        act_counts.get(e["actuator_recommended"], 0) + 1
check("actuator-map: rails per actuator + counts AK80x8 AK45x9 AK70x3 AK60x6 ST3215x6",
      all(e["rail_v"] == rails[e["actuator_recommended"]] for e in entries)
      and act_counts == {"AK80-6": 8, "AK45-10": 9, "AK70-10": 3,
                         "AK60-6": 6, "ST3215": 6})
check("actuator-map: fingers F1-F12 outside the 32, mic out, credits present",
      "F1-F12" in amap["note"] and "No microphone" in amap["note"]
      and "@tetsuoai" in amap["credits"] and "@a_g_e_n_c" in amap["credits"]
      and not any("XL330" in e["actuator_recommended"] for e in entries))
check("README + llms.txt + electrical-harness link actuator-map",
      "actuator-map" in readme and "actuator-map" in llms
      and "actuator-map" in (ROOT / "docs/electrical-harness.md").read_text())

# --- 24. calibration record agrees with joints + actuator-map ------------
# Generated by tools/generate_calibration.py. Identity fields must match
# joints.json / actuator-map.json exactly (one ID system); measured
# fields and status must agree -- filled-but-UNCALIBRATED and
# CALIBRATED-but-null are both lies about hardware that may not exist.
cal = load_json("public/api/calibration.json")
centries = cal.get("entries", [])
MEASURED = ["firmware", "zero_offset_deg", "encoder_at_reference_pose",
            "sign_confirmed", "mech_min_deg_measured",
            "mech_max_deg_measured", "backlash_deg_measured",
            "rest_current_a_measured", "calibrated_on", "calibrated_by"]
check("calibration: PROPOSAL, 32 entries, label_ids 1..32 in joints order",
      cal.get("status") == "PROPOSAL" and cal.get("dof") == 32
      and [e["label_id"] for e in centries] == list(range(1, 33))
      and [e["joint"] for e in centries] == names)
amap_by_joint = {e["joint"]: e for e in entries}
check("calibration: axis/sign/limits + actuator/bus match source tables",
      all(e["axis"] == by_name[e["joint"]]["axis"]
          and e["sign"] == by_name[e["joint"]]["sign"]
          and e["min_deg"] == by_name[e["joint"]]["min_deg"]
          and e["max_deg"] == by_name[e["joint"]]["max_deg"]
          and e["actuator_recommended"]
              == amap_by_joint[e["joint"]]["actuator_recommended"]
          and e["bus"] == amap_by_joint[e["joint"]]["bus"]
          and e["bus_id_proposed"]
              == amap_by_joint[e["joint"]]["bus_id_proposed"]
          for e in centries))
check("calibration: status/measured fields agree, count honest",
      all((e["status"] == "UNCALIBRATED"
           and all(e[f] is None for f in MEASURED))
          or (e["status"] == "CALIBRATED"
              and all(e[f] is not None for f in MEASURED)
              and e["sign_confirmed"] is True)
          for e in centries)
      and cal.get("calibrated")
          == sum(1 for e in centries if e["status"] == "CALIBRATED"))
check("calibration: measured mech limits inside published limits",
      all(e["mech_min_deg_measured"] is None
          or (e["min_deg"] <= e["mech_min_deg_measured"]
              < e["mech_max_deg_measured"] <= e["max_deg"])
          for e in centries))
check("calibration: fingers F1-F12 outside the 32, mic out, credits present",
      "F1-F12" in cal["note"] and "No microphone" in cal["note"]
      and "@tetsuoai" in cal["credits"] and "@a_g_e_n_c" in cal["credits"]
      and not any("XL330" in e["actuator_recommended"] for e in centries))
check("README + llms.txt + safety-bringup + calibration.md link calibration",
      "calibration.json" in readme and "calibration.json" in llms
      and "calibration.md" in readme
      and "calibration" in (ROOT / "docs/safety-bringup.md").read_text()
      and "@tetsuoai" in (ROOT / "docs/calibration.md").read_text())

# --- 25. power-budget agrees with actuator-map + power tree --------------
# Generated by tools/generate_power_budget.py. Load counts must match
# actuator-map rail_v exactly (one power tree, not two); measured
# fields and status must agree; no runtime claim while any rail is
# unmeasured -- a runtime number before measurement is invented.
pb = load_json("public/api/power-budget.json")
prails = pb.get("rails", [])
PMEASURED = ["continuous_current_a_measured", "peak_current_a_measured",
             "fuse_rating_a", "wire_gauge_awg", "measured_on",
             "measured_by"]
rail_joint_counts = {}
for e in entries:
    rail_joint_counts[e["rail_v"]] = rail_joint_counts.get(e["rail_v"], 0) + 1
check("power-budget: PROPOSAL, rails 48/24/12/5, joint loads match actuator-map",
      pb.get("status") == "PROPOSAL" and pb.get("dof") == 32
      and [r["rail_v"] for r in prails] == [48, 24, 12, 5]
      and all(r["joint_loads"] == rail_joint_counts.get(r["rail_v"], 0)
              for r in prails)
      and sum(r["joint_loads"] for r in prails) == 32)
check("power-budget: per-rail actuator counts match actuator-map",
      all(r["actuators"] == {a: sum(1 for e in entries
                                    if e["rail_v"] == r["rail_v"]
                                    and e["actuator_recommended"] == a)
                             for a in r["actuators"]}
          and sum(r["actuators"].values()) == r["joint_loads"]
          for r in prails))
check("power-budget: status/measured fields agree, count honest",
      all((r["status"] == "UNMEASURED"
           and all(r[f] is None for f in PMEASURED))
          or (r["status"] == "MEASURED"
              and all(r[f] is not None for f in PMEASURED)
              and r["peak_current_a_measured"]
                  >= r["continuous_current_a_measured"])
          for r in prails)
      and pb.get("measured_rails")
          == sum(1 for r in prails if r["status"] == "MEASURED"))
check("power-budget: no runtime claim while any rail unmeasured",
      pb.get("runtime_h_measured") is None
      or pb.get("measured_rails") == len(prails))
check("power-budget: pack fit UNPROVEN, fingers F1-F12 on 5V, mic out, credits",
      "UNPROVEN" in pb["pack_recommended_pick"]["fit_status"]
      and [r["finger_loads"] for r in prails] == [0, 0, 0, 12]
      and "F1-F12" in pb["note"] and "No microphone" in pb["note"]
      and "@tetsuoai" in pb["credits"] and "@a_g_e_n_c" in pb["credits"])
check("README + llms.txt + electrical-harness + power-budget.md link power-budget",
      "power-budget.json" in readme and "power-budget.json" in llms
      and "power-budget.md" in readme
      and "power-budget" in (ROOT / "docs/electrical-harness.md").read_text()
      and "@tetsuoai" in (ROOT / "docs/power-budget.md").read_text())

# --- 26. safety hazards / bench rules reconciled into safety-bringup -----
# One safety doc, not two: the hazard list, bench rules and open items
# live in docs/safety-bringup.md. Mass figures must match parts.md,
# dead-man window must match mcp.md, and undecided items stay labelled
# open/TBD rather than acquiring invented ratings.
safety = (ROOT / "docs/safety-bringup.md").read_text()
check("safety: hazards fall/pinch/battery/heat/unexpected-motion present",
      all(h in safety for h in ["**Fall.**", "**Pinch and crush.**",
                                "**Battery.**", "**Heat.**",
                                "**Unexpected motion.**", "fall radius"]))
check("safety: mass figures match parts.md (~32 kg / ~35 kg outfit)",
      "~32 kg" in safety and "~35 kg" in safety
      and "~32 kg" in (ROOT / "docs/parts.md").read_text())
check("safety: E-stop every gate, fuses never uprated, reject-not-clamp",
      "E-stop test at every gate" in safety
      and "never uprated" in safety
      and "Reject, don't clamp" in safety)
check("safety: dead-man 2 s matches mcp.md, bench rules + open items",
      "motion stops 2 s" in safety
      and "Dead-man:** 2 s" in (ROOT / "docs/mcp.md").read_text()
      and "## Bench rules" in safety
      and "One person owns the E-stop" in safety
      and "## Open items (not decided here)" in safety
      and "undesigned" in safety)
check("safety: credits, mic out, linked from README + llms + testing",
      "@tetsuoai" in safety and "@a_g_e_n_c" in safety
      and "Mic is out" in safety
      and "safety-bringup.md" in readme
      and "safety-bringup.md" in llms
      and "safety-bringup.md" in (ROOT / "docs/testing.md").read_text())

# --- 27. fabrication manifest generated from parts.json --------------------
# The manifest is generated (tools/generate_fabrication_manifest.py),
# one row per structure/shell quote line in parts.json. Catalogue
# fasteners are bought, not fabricated, and must stay out. While no
# CAD exists, no row may claim a cad_file, a tolerance, or a quote.
fab_doc = (ROOT / "docs/fabrication-manifest.md").read_text()
fab_source = [p for p in load_json("public/api/parts.json")["parts"]
              if p["subsystem"] in ("Hip structure", "Frame / struts",
                                    "Shell and chrome finish")]
check("fabrication: rows == structure/shell lines in parts.json",
      [(r["part"], int(r["qty"]), r["material"]) for r in fab]
      == [(p["part"], p["qty"], p["material"]) for p in fab_source],
      f"{len(fab)} fab rows vs {len(fab_source)} source lines")
check("fabrication: processes known, fasteners excluded, mic out",
      all(r["process"] in ("CNC", "MJF", "SLM", "plating", "SLA")
          for r in fab)
      and not any("screw" in r["part"].lower()
                  or "dowel" in r["part"].lower()
                  or "mic" in r["part"].lower() for r in fab))
check("fabrication: no CAD claimed while quote-needed",
      all(r["quote_status"] == "quote-needed"
          and not r["cad_file"].strip()
          and r["tolerance"].startswith("TBD")
          and r["checked"] == "2026-12-14" for r in fab))
check("fabrication: generator + credits + mic out in doc, linked",
      "generate_fabrication_manifest.py" in fab_doc
      and "@tetsuoai" in fab_doc and "@a_g_e_n_c" in fab_doc
      and "Mic is out" in fab_doc
      and "fabrication-manifest.md" in readme
      and "fabrication-manifest" in llms)

print()
if FAILURES:
    print(f"RESULT: {len(FAILURES)} FAIL -- {', '.join(FAILURES)}")
    sys.exit(1)
print(f"RESULT: ALL PASS ({len(names)} DOF, {len(parts)} parts rows, {len(fab)} fab rows)")
