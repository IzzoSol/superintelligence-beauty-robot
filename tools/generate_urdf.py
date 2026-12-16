#!/usr/bin/env python3
"""Generate the SI-01 URDF skeleton from public/api/joints.json.

PROPOSAL / SIM ONLY. Joint names and limits come from our own joint table
(ankle limits from the CAD sheet, every other limit a placeholder). Link
lengths below are PLACEHOLDER proportions for a kinematic skeleton only:
they are not measured from CAD and must be replaced when real CAD
(STEP/STL) exists. Segment links carry PLACEHOLDER collision cylinders
and placeholder mass/inertia (SEGMENTS below) so dynamics simulators can
load the skeleton; those numbers are not measured, not a mass budget, and
must not be used to size actuators or structure. No visual meshes.
Likeness is priority #1 and lives in the face/head shell CAD, which does
not exist yet -- this file deliberately contains no head geometry.
No microphone: mic is out of the design.
Reference pattern only (licence: do not copy): Asimov docs
https://docs.asimov.inc and asimovinc/asimov-1 (CERN-OHL-S-2.0 hardware /
GPL-2.0 software). This repo: Apache-2.0. Nothing here is copied from it.

Frame conversion: joints.json uses the scene frame (+X robot left, +Y up,
+Z forward). URDF here uses +X forward, +Y left, +Z up, so a scene axis
maps x->y, y->z, z->x. Each joint's axis vector is multiplied by its
joints.json `sign` (sim convention: rotation about the scene axis =
sign * joint value; right-side roll/yaw mirrored), so a positive joint
value is the same anatomical motion here as in the sim and the table's
limits keep their meaning on both sides. Sign conventions still need a
hardware/CAD check before any controller uses this file.

Usage: python3 tools/generate_urdf.py [--check]
  default: write public/api/si01.urdf
  --check: fail if the committed URDF differs from a fresh generation
"""
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JOINTS = ROOT / "public" / "api" / "joints.json"
OUT = ROOT / "public" / "api" / "si01.urdf"

# Scene axis -> URDF axis vector (see frame conversion above).
AXIS = {"x": (0, 1, 0), "y": (0, 0, 1), "z": (1, 0, 0)}


def axis_xyz(dof):
    """URDF/MJCF axis vector for a joints.json DOF, sign applied."""
    assert dof["sign"] in (1, -1), dof
    return " ".join(str(dof["sign"] * c) for c in AXIS[dof["axis"]])

# PLACEHOLDER link offsets in metres (URDF frame), TBD from CAD.
# (parent_link, child_link, xyz) for the fixed placement of each chain root;
# serial joints inside a group share the group origin (zero offset).
WAIST_XYZ = "0 0 0.10"
NECK_XYZ = "0 0 0.45"
SHOULDER_XYZ = {"L": "0 0.20 0.38", "R": "0 -0.20 0.38"}
ELBOW_XYZ = "0 0 -0.28"
WRIST_XYZ = "0 0 -0.26"
HIP_XYZ = {"L": "0 0.10 -0.05", "R": "0 -0.10 -0.05"}
KNEE_XYZ = "0 0 -0.40"
ANKLE_XYZ = "0 0 -0.40"

# PLACEHOLDER segment collision/inertia, TBD from CAD + weighed hardware.
# link -> (radius_m, length_m, centre_xyz, mass_kg). Cylinder axis is the
# link's local Z (URDF convention); lengths match the placeholder offsets
# above (upper arm 0.28, forearm 0.26, thigh/shin 0.40, torso 0.45 up).
# head_link is deliberately absent: likeness #1 lives in the head shell
# CAD, which does not exist yet, so no head geometry or mass is invented.
SEGMENTS = {
    "base_link": (0.11, 0.14, "0 0 0", 4.0),
    "torso_link": (0.13, 0.45, "0 0 0.225", 8.0),
    "l_upper_arm_link": (0.045, 0.28, "0 0 -0.14", 1.2),
    "r_upper_arm_link": (0.045, 0.28, "0 0 -0.14", 1.2),
    "l_forearm_link": (0.04, 0.26, "0 0 -0.13", 0.9),
    "r_forearm_link": (0.04, 0.26, "0 0 -0.13", 0.9),
    "l_hand_link": (0.035, 0.12, "0 0 -0.06", 0.4),
    "r_hand_link": (0.035, 0.12, "0 0 -0.06", 0.4),
    "l_thigh_link": (0.07, 0.40, "0 0 -0.20", 3.0),
    "r_thigh_link": (0.07, 0.40, "0 0 -0.20", 3.0),
    "l_shin_link": (0.055, 0.40, "0 0 -0.20", 2.0),
    "r_shin_link": (0.055, 0.40, "0 0 -0.20", 2.0),
    "l_foot_link": (0.045, 0.09, "0.04 0 -0.045", 0.8),
    "r_foot_link": (0.045, 0.09, "0.04 0 -0.045", 0.8),
}


def load_joints():
    data = json.loads(JOINTS.read_text())
    by_name = {}
    for group in data["groups"]:
        for dof in group["dofs"]:
            by_name[dof["name"]] = dof
    assert len(by_name) == data["dof"] == 32, f"expected 32 DOF, got {len(by_name)}"
    return by_name


def build(by_name):
    robot = ET.Element("robot", {"name": "si01"})
    links = []

    def link(name):
        links.append(name)
        el = ET.SubElement(robot, "link", {"name": name})
        if name in SEGMENTS:
            radius, length, centre, mass = SEGMENTS[name]
            # Solid-cylinder inertia about its centre (placeholder only).
            i_axial = 0.5 * mass * radius ** 2
            i_trans = mass * (3 * radius ** 2 + length ** 2) / 12
            inertial = ET.SubElement(el, "inertial")
            ET.SubElement(inertial, "origin", {"xyz": centre, "rpy": "0 0 0"})
            ET.SubElement(inertial, "mass", {"value": str(mass)})
            ET.SubElement(inertial, "inertia", {
                "ixx": f"{i_trans:.6f}", "ixy": "0", "ixz": "0",
                "iyy": f"{i_trans:.6f}", "iyz": "0",
                "izz": f"{i_axial:.6f}"})
            collision = ET.SubElement(el, "collision")
            ET.SubElement(collision, "origin", {"xyz": centre, "rpy": "0 0 0"})
            geom = ET.SubElement(collision, "geometry")
            ET.SubElement(geom, "cylinder",
                          {"radius": str(radius), "length": str(length)})

    def joint(name, parent, child, xyz):
        dof = by_name[name]
        j = ET.SubElement(robot, "joint", {"name": name, "type": "revolute"})
        ET.SubElement(j, "parent", {"link": parent})
        ET.SubElement(j, "child", {"link": child})
        ET.SubElement(j, "origin", {"xyz": xyz, "rpy": "0 0 0"})
        ET.SubElement(j, "axis", {"xyz": axis_xyz(dof)})
        # effort/velocity 0 = TBD, not rated; do not drive hardware from this.
        ET.SubElement(j, "limit", {
            "lower": f"{math.radians(dof['min_deg']):.4f}",
            "upper": f"{math.radians(dof['max_deg']):.4f}",
            "effort": "0",
            "velocity": "0",
        })

    def chain(names, parent, end_link, first_xyz):
        """Serial revolute chain; intermediate links named after each joint."""
        prev = parent
        for i, name in enumerate(names):
            child = end_link if i == len(names) - 1 else f"{name.lower()}_link"
            link(child)
            joint(name, prev, child, first_xyz if i == 0 else "0 0 0")
            prev = child
        return prev

    link("base_link")  # pelvis
    torso = chain(["Waist_Yaw", "Waist_Pitch", "Waist_Roll"],
                  "base_link", "torso_link", WAIST_XYZ)
    chain(["Neck_Yaw", "Neck_Pitch", "Neck_Roll"], torso, "head_link", NECK_XYZ)
    for side in ("L", "R"):
        upper = chain([f"{side}_Shoulder_Pitch", f"{side}_Shoulder_Roll",
                       f"{side}_Shoulder_Yaw"], torso,
                      f"{side.lower()}_upper_arm_link", SHOULDER_XYZ[side])
        fore = chain([f"{side}_Elbow"], upper,
                     f"{side.lower()}_forearm_link", ELBOW_XYZ)
        chain([f"{side}_Wrist_Pitch", f"{side}_Wrist_Roll", f"{side}_Wrist_Yaw"],
              fore, f"{side.lower()}_hand_link", WRIST_XYZ)
        thigh = chain([f"{side}_Hip_Pitch", f"{side}_Hip_Roll", f"{side}_Hip_Yaw"],
                      "base_link", f"{side.lower()}_thigh_link", HIP_XYZ[side])
        shin = chain([f"{side}_Knee"], thigh, f"{side.lower()}_shin_link", KNEE_XYZ)
        chain([f"{side}_Ankle_Pitch", f"{side}_Ankle_Roll"], shin,
              f"{side.lower()}_foot_link", ANKLE_XYZ)

    ET.indent(robot, space="  ")
    header = (
        '<?xml version="1.0"?>\n'
        "<!-- Super Intelligence Beauty (SI-01) URDF skeleton. PROPOSAL/SIM ONLY.\n"
        "     Generated by tools/generate_urdf.py from public/api/joints.json.\n"
        "     Placeholder link lengths + placeholder collision/mass on segment\n"
        "     links (not measured, no head geometry), effort+velocity unrated\n"
        "     (0 = TBD). Ankle limits from CAD sheet; all other limits\n"
        "     placeholder. Replace from real CAD before fabrication or control.\n"
        "     Character created by Tetsuo (@tetsuoai); AgenC (@a_g_e_n_c). -->\n"
    )
    return header + ET.tostring(robot, encoding="unicode") + "\n"


def main():
    text = build(load_joints())
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text() != text:
            print("FAIL: public/api/si01.urdf is stale; rerun tools/generate_urdf.py")
            return 1
        print("PASS: si01.urdf matches joints.json generation")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text)} bytes, 32 revolute joints)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
