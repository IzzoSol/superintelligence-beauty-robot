#!/usr/bin/env python3
"""Cross-file consistency gate for the Super Intelligence Beauty (SI-01) repo.

Own code, written for this project. The staged-check pattern is inspired by
public humanoid build documentation (docs.asimov.inc, reference only);
no specifications, text or code are copied from it.

Checks (exit 1 on any failure):
 1. joints.json: declared DOF == actual, unique names, min<max,
    deg<->rad agree, ankle limits match the CAD sheet values,
    left/right mirror pairs share limits.
 2. si01.urdf / si01.xml: same joint set and limits (rad) as joints.json;
    MJCF has one freejoint, a z=0 ground plane, foot soles just above
    it at zero pose, and one position actuator per joint with
    ctrlrange == joint limits; URDF tree is valid (single root pelvis);
    JSON duplicated across public/api + mcp/data stays identical.
 3. parts.json copies (public/api + mcp/data) identical; no microphone
    part; parts.csv rows match parts.json part/qty/status.
 4. actuator-map.json: one entry per joint, bus IDs unique per bus,
    actuator counts match the actuator quantities in parts.json.
 5. Credits for Tetsuo (@tetsuoai) and AgenC (@a_g_e_n_c) present in
    README.md; no forbidden-name mention in README/CHANGELOG/docs/scripts.
 6. Every docs/*.md page carries both credits, states mic-out, and
    is linked from README.md (dynamic list: a new doc is enforced
    automatically, no validator edit needed).
 7. Relative Markdown links in README/CHANGELOG/docs resolve on disk.
"""
import csv
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


joints_doc = json.loads((ROOT / "public/api/joints.json").read_text())
joints = [d for g in joints_doc["groups"] for d in g["dofs"]]
by_name = {j["name"]: j for j in joints}
check(joints_doc["dof"] == len(joints) == 32, f"dof count 32 (got {len(joints)})")
check(len(by_name) == len(joints), "joint names unique")
for j in joints:
    ok = (j["min_deg"] < j["max_deg"]
          and abs(math.radians(j["min_deg"]) - j["min_rad"]) < 2e-4
          and abs(math.radians(j["max_deg"]) - j["max_rad"]) < 2e-4)
    if not ok:
        check(False, f"{j['name']} limits/deg-rad consistent")
check(all(j["min_deg"] < j["max_deg"] for j in joints), "all min<max, deg/rad agree")

# Ankle limits are the only sheet-sourced ones: dorsiflexion 20,
# plantarflexion 45, inversion/eversion +-20 (sign per joints.md).
for side in "LR":
    p, r = by_name[f"{side}_Ankle_Pitch"], by_name[f"{side}_Ankle_Roll"]
    check({abs(p["min_deg"]), abs(p["max_deg"])} == {20, 45}
          and p["limit_source"] != "placeholder",
          f"{side}_Ankle_Pitch sheet limits 20/45")
    check((r["min_deg"], r["max_deg"]) == (-20, 20)
          and r["limit_source"] != "placeholder",
          f"{side}_Ankle_Roll sheet limits +-20")

mirror_bad = [n for n in by_name if n.startswith("L_")
              and (by_name[n]["min_deg"], by_name[n]["max_deg"])
              != (by_name["R_" + n[2:]]["min_deg"], by_name["R_" + n[2:]]["max_deg"])]
check(not mirror_bad, f"L/R mirror limits identical {mirror_bad or ''}")

urdf = ET.parse(ROOT / "public/api/si01.urdf").getroot()
u = {j.get("name"): (float(j.find("limit").get("lower")),
                     float(j.find("limit").get("upper")))
     for j in urdf.findall("joint") if j.find("limit") is not None}
check(set(u) == set(by_name), f"URDF joint set == joints.json ({len(u)})")
check(all(abs(u[n][0] - by_name[n]["min_rad"]) < 2e-4
          and abs(u[n][1] - by_name[n]["max_rad"]) < 2e-4 for n in u),
      "URDF limits == joints.json (rad)")

mjcf = ET.parse(ROOT / "public/api/si01.xml").getroot()
m = {j.get("name"): tuple(float(x) for x in j.get("range").split())
     for j in mjcf.iter("joint") if j.get("name") and j.get("range")}
check(set(m) == set(by_name), f"MJCF joint set == joints.json ({len(m)})")
check(all(abs(m[n][0] - by_name[n]["min_rad"]) < 2e-4
          and abs(m[n][1] - by_name[n]["max_rad"]) < 2e-4 for n in m),
      "MJCF ranges == joints.json (rad)")
check(len(list(mjcf.iter("freejoint"))) == 1,
      "MJCF exactly one freejoint (floating base)")
floors = [g for g in mjcf.iter("geom") if g.get("type") == "plane"]
check(len(floors) == 1 and floors[0].get("name") == "floor",
      "MJCF exactly one ground plane (floor)")
opt = mjcf.find("option")
check(opt is not None and opt.get("gravity") == "0 0 -9.81",
      "MJCF gravity explicit (0 0 -9.81)")
# Zero-pose foot sole height: accumulate body z offsets down the tree.
soles = {}
def walk(body, z):
    z += float(body.get("pos", "0 0 0").split()[2])
    if body.get("name") in ("L_foot", "R_foot"):
        half = float(body.find("geom").get("size").split()[2])
        soles[body.get("name")] = z - half
    for child in body.findall("body"):
        walk(child, z)
for b in mjcf.find("worldbody").findall("body"):
    walk(b, 0.0)
check(set(soles) == {"L_foot", "R_foot"}
      and all(0 < v < 0.05 for v in soles.values()),
      f"MJCF foot soles 0-50mm above floor at zero pose "
      f"({ {k: round(v, 3) for k, v in soles.items()} })")
acts = {a.get("joint"): tuple(float(x) for x in a.get("ctrlrange").split())
        for a in mjcf.iter("position") if a.get("joint") and a.get("ctrlrange")}
check(set(acts) == set(by_name),
      f"MJCF position actuators == joints.json ({len(acts)})")
check(all(abs(acts[n][0] - by_name[n]["min_rad"]) < 2e-4
          and abs(acts[n][1] - by_name[n]["max_rad"]) < 2e-4 for n in acts),
      "MJCF actuator ctrlrange == joint limits (rad)")

# URDF tree: every parent/child is a declared link, one root, no
# link is the child of two joints.
u_links = [l.get("name") for l in urdf.findall("link")]
u_par = [j.find("parent").get("link") for j in urdf.findall("joint")]
u_chi = [j.find("child").get("link") for j in urdf.findall("joint")]
check(len(set(u_links)) == len(u_links)
      and all(x in u_links for x in u_par + u_chi)
      and len(set(u_chi)) == len(u_chi)
      and [l for l in u_links if l not in u_chi] == ["pelvis"],
      f"URDF tree valid: {len(u_links)} links, single root pelvis")

# Every JSON duplicated across public/api + mcp/data must stay identical
# (dynamic: any future duplicated file is enforced automatically).
dup = sorted(p.name for p in (ROOT / "public/api").glob("*.json")
             if (ROOT / "mcp/data" / p.name).exists())
check(all(json.loads((ROOT / "public/api" / n).read_text())
          == json.loads((ROOT / "mcp/data" / n).read_text()) for n in dup),
      f"duplicated JSON copies identical {dup}")

parts_pub = (ROOT / "public/api/parts.json").read_text()
parts_mcp = (ROOT / "mcp/data/parts.json").read_text()
check(json.loads(parts_pub) == json.loads(parts_mcp), "parts.json copies identical")
parts = json.loads(parts_pub)["parts"]
check(not any(re.search(r"microphone|\bmic\b|INMP441", json.dumps(p), re.I)
              for p in parts), "no microphone in parts (mic out)")
rows = list(csv.DictReader((ROOT / "public/api/parts.csv").open()))
check(len(rows) == len(parts), f"parts.csv rows == parts ({len(rows)})")
key = lambda p: (p.get("part") or p.get("name"), str(p.get("qty")), p.get("status"))
check(sorted(map(key, rows)) == sorted(map(key, parts)),
      "parts.csv part/qty/status match parts.json")

amap = json.loads((ROOT / "public/api/actuator-map.json").read_text())["map"]
check(sorted(e["joint"] for e in amap) == sorted(by_name),
      f"actuator-map joints == joints.json ({len(amap)})")
bus_ids = [(e["bus"], e["bus_id"]) for e in amap]
check(len(set(bus_ids)) == len(bus_ids), "actuator-map bus IDs unique per bus")
from collections import Counter
map_counts = Counter(e["actuator"] for e in amap)
part_counts = Counter()
for p in parts:
    if "actuator" in p["subsystem"].lower() and "Finger" not in p["subsystem"]:
        # parts.json names carry suffixes like "(with driver)"; match by
        # the model token the map uses.
        for model in map_counts:
            if model.split()[-2] in p["part"] or model in p["part"]:
                part_counts[model] += p["qty"]
check(map_counts == part_counts,
      f"actuator counts map == parts.json {dict(map_counts)}")

readme = (ROOT / "README.md").read_text()
check("@tetsuoai" in readme and "@a_g_e_n_c" in readme,
      "README credits Tetsuo @tetsuoai / AgenC @a_g_e_n_c")
scanned = [ROOT / "README.md", ROOT / "CHANGELOG.md",
           *sorted((ROOT / "docs").rglob("*.md")),
           *sorted((ROOT / "scripts").glob("*.py"))]
hits = [str(p.relative_to(ROOT)) for p in scanned
        if re.search(r"\b"+"mu"+"se"+r"\b", p.read_text(), re.I)]
check(not hits, f"no forbidden-name mention in docs/scripts {hits or ''}")

for doc in sorted(p.stem for p in (ROOT / "docs").glob("*.md")):
    p = ROOT / "docs" / f"{doc}.md"
    text = p.read_text() if p.exists() else ""
    check(p.exists() and "@tetsuoai" in text and "@a_g_e_n_c" in text
          and re.search(r"no microphone|mic is out|microphone is part", text, re.I)
          and f"docs/{doc}.md" in readme,
          f"docs/{doc}.md exists, credits + mic-out, linked from README")

# Relative Markdown links in README/CHANGELOG/docs must resolve on disk
# (site-absolute /api/... links break in the repo file view; use
# ../public/api/... from docs/).
broken = []
for p in [ROOT / "README.md", ROOT / "CHANGELOG.md",
          *sorted((ROOT / "docs").glob("*.md"))]:
    for target in re.findall(r"\]\(([^)]+)\)", p.read_text()):
        t = target.split("#")[0].strip()
        if not t or "://" in t or t.startswith("mailto:"):
            continue
        if not (p.parent / t).exists():
            broken.append(f"{p.relative_to(ROOT)}->{target}")
check(not broken, f"relative doc links resolve {broken or ''}")

print(f"\n{'ALL PASS' if not fails else str(len(fails)) + ' FAILURES'} "
      f"({len(joints)} joints, {len(parts)} part lines)")
sys.exit(1 if fails else 0)
