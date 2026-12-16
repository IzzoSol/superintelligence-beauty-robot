#!/usr/bin/env python3
"""Generate the SI-01 MJCF skeleton from public/api/joints.json.

PROPOSAL / SIM ONLY. Same single source of truth as the URDF: joint names,
limits, axes and placeholder link offsets are imported from
tools/generate_urdf.py so MJCF and URDF cannot drift apart. Link lengths
are PLACEHOLDER proportions, not CAD-measured; segment bodies carry
placeholder capsule geoms + mass imported from generate_urdf.SEGMENTS (not
measured, no head geom), there are no meshes and no actuators
(effort/velocity unrated). Sensors mirror the deployable actor
observations in docs/locomotion-training.md only: jointpos/jointvel for
the 15 leg+waist DOFs and a torso IMU site (gyro/accelerometer/
framequat; projected gravity is derived from orientation, as on the
BNO085). No foot/contact sensors -- none in the BOM. Do not tune a
controller or drive hardware from this file. Likeness is priority #1 and
lives in the face/head shell CAD, which does not exist yet; this file
deliberately contains no head geometry. No microphone: mic is out.
Reference pattern only (licence: do not copy): Asimov docs
https://docs.asimov.inc and asimovinc/asimov-1 (CERN-OHL-S-2.0 hardware /
GPL-2.0 software). This repo: Apache-2.0. Nothing here is copied from it.

Frame matches the URDF: +X forward, +Y left, +Z up (converted from the
joint table's scene frame in generate_urdf.py, per-joint `sign` applied to
the axis vector). Joint ranges are degrees (compiler angle="degree"),
copied exactly from joints.json min/max_deg. Sign conventions still need
a CAD/hardware check.

Usage: python3 tools/generate_mjcf.py [--check]
  default: write public/api/si01.xml
  --check: fail if the committed MJCF differs from a fresh generation
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_urdf import (  # noqa: E402  (same-source constants, no drift)
    ANKLE_XYZ, ELBOW_XYZ, HIP_XYZ, KNEE_XYZ, NECK_XYZ, SEGMENTS,
    SHOULDER_XYZ, axis_xyz, WAIST_XYZ, WRIST_XYZ, load_joints,
)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "api" / "si01.xml"


def build(by_name):
    mujoco = ET.Element("mujoco", {"model": "si01"})
    ET.SubElement(mujoco, "compiler", {"angle": "degree", "autolimits": "true"})
    world = ET.SubElement(mujoco, "worldbody")
    bodies = []

    def body(parent, name, pos):
        bodies.append(name)
        el = ET.SubElement(parent, "body", {"name": name, "pos": pos})
        if name in SEGMENTS:
            radius, length, centre, mass = SEGMENTS[name]
            cx, cy, cz = (float(v) for v in centre.split())
            half = length / 2
            ET.SubElement(el, "geom", {
                "name": f"{name}_geom", "type": "capsule",
                "fromto": f"{cx} {cy} {cz - half} {cx} {cy} {cz + half}",
                "size": str(radius), "mass": str(mass),
                "rgba": "0.6 0.6 0.6 0.35"})
        return el

    def chain(names, parent, end_link, first_xyz):
        """Serial hinge chain; intermediate bodies named after each joint."""
        prev = parent
        for i, name in enumerate(names):
            child_name = end_link if i == len(names) - 1 else f"{name.lower()}_link"
            child = body(prev, child_name, first_xyz if i == 0 else "0 0 0")
            dof = by_name[name]
            ET.SubElement(child, "joint", {
                "name": name, "type": "hinge", "axis": axis_xyz(dof),
                "range": f"{dof['min_deg']} {dof['max_deg']}",
                "limited": "true",
            })
            prev = child
        return prev

    base = body(world, "base_link", "0 0 0")  # pelvis
    torso = chain(["Waist_Yaw", "Waist_Pitch", "Waist_Roll"],
                  base, "torso_link", WAIST_XYZ)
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
                      base, f"{side.lower()}_thigh_link", HIP_XYZ[side])
        shin = chain([f"{side}_Knee"], thigh, f"{side.lower()}_shin_link", KNEE_XYZ)
        chain([f"{side}_Ankle_Pitch", f"{side}_Ankle_Roll"], shin,
              f"{side.lower()}_foot_link", ANKLE_XYZ)

    assert len(bodies) == 33, f"expected 33 bodies, got {len(bodies)}"

    # Deployable actor observations only (docs/locomotion-training.md):
    # leg+waist joint pos/vel (15+15) + torso IMU. No foot/contact
    # sensors (none in the BOM), no base linear velocity (unmeasured).
    ET.SubElement(torso, "site", {"name": "imu_site", "pos": "0 0 0"})
    actor_joints = ["Waist_Yaw", "Waist_Pitch", "Waist_Roll"] + [
        f"{s}_{j}" for s in ("L", "R")
        for j in ("Hip_Pitch", "Hip_Roll", "Hip_Yaw", "Knee",
                  "Ankle_Pitch", "Ankle_Roll")]
    assert len(actor_joints) == 15
    sensors = ET.SubElement(mujoco, "sensor")
    for name in actor_joints:
        ET.SubElement(sensors, "jointpos",
                      {"name": f"{name}_pos", "joint": name})
        ET.SubElement(sensors, "jointvel",
                      {"name": f"{name}_vel", "joint": name})
    ET.SubElement(sensors, "gyro", {"name": "imu_gyro", "site": "imu_site"})
    ET.SubElement(sensors, "accelerometer",
                  {"name": "imu_accel", "site": "imu_site"})
    ET.SubElement(sensors, "framequat",
                  {"name": "imu_quat", "objtype": "site", "objname": "imu_site"})
    ET.indent(mujoco, space="  ")
    header = (
        '<?xml version="1.0"?>\n'
        "<!-- Super Intelligence Beauty (SI-01) MJCF skeleton. PROPOSAL/SIM ONLY.\n"
        "     Generated by tools/generate_mjcf.py from public/api/joints.json\n"
        "     (same source as si01.urdf). Placeholder link lengths + placeholder\n"
        "     capsule geoms/mass on segment bodies (not measured, no head geom),\n"
        "     no meshes, no actuators. Sensors = deployable actor set only\n"
        "     (15 leg+waist joint pos/vel + torso IMU; no foot/contact).\n"
        "     Ankle limits from CAD sheet; all\n"
        "     other limits placeholder. Replace from real CAD before control.\n"
        "     Character created by Tetsuo (@tetsuoai); AgenC (@a_g_e_n_c). -->\n"
    )
    return header + ET.tostring(mujoco, encoding="unicode") + "\n"


def main():
    text = build(load_joints())
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text() != text:
            print("FAIL: public/api/si01.xml is stale; rerun tools/generate_mjcf.py")
            return 1
        print("PASS: si01.xml matches joints.json generation")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text)} bytes, 32 hinge joints)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
