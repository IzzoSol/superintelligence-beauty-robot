#!/usr/bin/env python3
"""Generate public/api/actuator-map.json: joint -> actuator -> bus -> ID.

Own code for Super Intelligence Beauty (SI-01). The staged, labelled
bring-up pattern follows public humanoid build documentation
(docs.asimov.inc) as reference only; no specifications, text or code
are copied. Actuator picks and voltage rails come from this repo's own
docs/build-it.md / parts.json. Bus IDs are a PROPOSAL for hardware
that does not exist yet -- lock them at Gate 2 in docs/testing.md.
No microphone anywhere in this map (mic is out).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# group prefix -> (actuator part, bus, voltage rail)
RULES = [
    ("Neck",    "CubeMars AK45-10 KV75",     "can_upper", 24),
    ("Waist",   "CubeMars AK70-10 KV100",    "can_lower", 48),
    ("Shoulder", "CubeMars AK60-6 V1.1 KV140", "can_upper", 24),  # AK60-6 V1.1 is 24 V rated (CubeMars, checked 2026-12-17), never the 48 V rail
    ("Elbow",   "CubeMars AK45-10 KV75",     "can_upper", 24),
    ("Wrist",   "Waveshare ST3215",          "ttl_wrist", 12),
    ("Hip",     "CubeMars AK80-6 KV100",     "can_lower", 48),
    ("Knee",    "CubeMars AK80-6 KV100",     "can_lower", 48),
    ("Ankle",   "CubeMars AK45-10 KV75",     "can_lower", 24),
]


def rule_for(joint):
    for key, part, bus, volts in RULES:
        if key in joint:
            return part, bus, volts
    raise SystemExit(f"no actuator rule for joint {joint}")


joints_doc = json.loads((ROOT / "public/api/joints.json").read_text())
names = [d["name"] for g in joints_doc["groups"] for d in g["dofs"]]

# Deterministic bus order: lower body first, then upper, then wrist TTL.
bus_order = {"can_lower": 0, "can_upper": 1, "ttl_wrist": 2}
entries = []
for name in names:
    part, bus, volts = rule_for(name)
    entries.append({"joint": name, "actuator": part, "bus": bus,
                    "rail_v": volts})
entries.sort(key=lambda e: (bus_order[e["bus"]], e["joint"]))

counters = {}
for e in entries:
    counters[e["bus"]] = counters.get(e["bus"], 0) + 1
    e["bus_id"] = counters[e["bus"]]

doc = {
    "robot": "Super Intelligence Beauty (SI-01)",
    "status": "PROPOSAL",
    "note": ("Joint-to-actuator map for the recommended build. Bus IDs are "
             "proposed, not locked; CAN bitrate proposed 1 Mbps on "
             "both CAN buses (CubeMars AK driver spec; verify at "
             "Gate 2); each CAN bus terminated with exactly two 120 ohm "
             "resistors, one at each physical end (~60 ohm CAN_H to "
             "CAN_L power-off; external resistors fitted only where "
             "an end device is not already terminated). Fingers "
             "(12x DYNAMIXEL XL330-M288-T, 5 V TTL, tendon-driven) are "
             "not part of the 32 DOF and sit on their own ttl_fingers bus "
             "via the ROBOTIS U2D2 (signal only; 5 V rail separate). "
             "TTL baud proposed at each servo's factory default: "
             "ttl_wrist 1000000, ttl_fingers 57600 (verify at Gate 2). "
             "No microphone."),
    "credits": "Created by Tetsuo (@tetsuoai); AgenC (@a_g_e_n_c) credited.",
    "buses": {
        "can_lower": {"adapter": "Waveshare USB-CAN-A #1",
                      "bitrate_bps": 1000000,
                      "termination_ohm": 120,
                      "terminators": 2,
                      "joints": counters["can_lower"]},
        "can_upper": {"adapter": "Waveshare USB-CAN-A #2",
                      "bitrate_bps": 1000000,
                      "termination_ohm": 120,
                      "terminators": 2,
                      "joints": counters["can_upper"]},
        "ttl_wrist": {"adapter": "2x Waveshare Bus Servo Adapter (A), one per wrist, USB mode",
                      "baud": 1000000,
                      "joints": counters["ttl_wrist"]},
        "ttl_fingers": {"adapter": "ROBOTIS U2D2 (USB to TTL, signal only)",
                        "baud": 57600,
                        "joints": 0, "actuators": 12},
    },
    "dof": len(entries),
    "map": entries,
}

out = ROOT / "public/api/actuator-map.json"
out.write_text(json.dumps(doc, indent=2) + "\n")
print(f"wrote {out.relative_to(ROOT)}: {len(entries)} joints, "
      f"buses {counters}")
