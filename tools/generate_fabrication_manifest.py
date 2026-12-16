#!/usr/bin/env python3
"""Generate public/api/fabrication-manifest.csv from parts.json.

Super Intelligence Beauty (SI-01). Character created by Tetsuo
(@tetsuoai); AgenC (@a_g_e_n_c). Mic is out: no microphone anywhere.
Likeness is priority #1; the face/head shell is among the rows below
and does not exist as CAD yet.

One row per structure/shell line in public/api/parts.json (subsystems
"Hip structure", "Frame / struts", "Shell and chrome finish" with
link_type "quote"). Catalogue fasteners are deliberately excluded --
they are bought, not fabricated, and live in parts.csv. Process is
read from the part name's leading token (CNC / MJF / SLM / plating /
SLA); an unrecognised token fails loudly instead of guessing.

Honest gap, not claimed: no downloadable CAD (STEP/STL) exists yet,
so every cad_file is empty, every tolerance is TBD and every row is
quote-needed. When CAD export lands, fill cad_file per row from the
actual exports (part file + revision), quote each process lot from
those files, and update CHECKED -- only then can a row leave
quote-needed. Regenerate after any parts.json structure/shell change;
--check fails if the committed CSV is stale. tools/validate_api.py
section 27 cross-checks the result against parts.json.

Reference pattern only (licence: do not copy): Asimov docs
https://docs.asimov.inc (CERN-OHL-S-2.0 hardware / GPL-2.0 software).
This repo: Apache-2.0. Nothing here is copied from it.

Usage: python3 tools/generate_fabrication_manifest.py [--check]
"""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public" / "api" / "fabrication-manifest.csv"
FIELDS = ["part", "qty", "process", "material", "finish", "cad_file",
          "tolerance", "quote_status", "checked"]
# Date the structure/shell lines were last checked against suppliers.
# Update only when the rows are actually re-checked / re-quoted.
CHECKED = "2026-12-14"
FAB_SUBSYSTEMS = {"Hip structure", "Frame / struts",
                  "Shell and chrome finish"}
PROCESS_BY_PREFIX = [("CNC", "CNC"), ("MJF", "MJF"), ("SLM", "SLM"),
                     ("Plating-grade", "plating"), ("SLA", "SLA")]


def process_for(part):
    for prefix, process in PROCESS_BY_PREFIX:
        if part.startswith(prefix):
            return process
    raise SystemExit(f"unknown fabrication process for part: {part!r}")


def render():
    doc = json.loads((ROOT / "public/api/parts.json").read_text())
    rows = []
    for p in doc["parts"]:
        if p["subsystem"] not in FAB_SUBSYSTEMS:
            continue
        if p.get("link_type") != "quote":
            raise SystemExit(
                f"structure/shell line is not quote-type: {p['part']!r}")
        if "mic" in p["part"].lower():
            raise SystemExit(f"mic line must never be fabricated: {p['part']!r}")
        rows.append({
            "part": p["part"], "qty": p["qty"],
            "process": process_for(p["part"]),
            "material": p["material"], "finish": "", "cad_file": "",
            "tolerance": "TBD - no CAD file yet",
            "quote_status": "quote-needed", "checked": CHECKED,
        })
    if not rows:
        raise SystemExit("no structure/shell lines found in parts.json")
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def main():
    text = render()
    if "--check" in sys.argv[1:]:
        if not OUT.exists() or OUT.read_text() != text:
            print("FAIL fabrication-manifest.csv is stale; "
                  "run tools/generate_fabrication_manifest.py")
            return 1
        print("PASS fabrication-manifest.csv up to date")
        return 0
    OUT.write_text(text)
    print(f"wrote {OUT.relative_to(ROOT)} "
          f"({text.count(chr(10)) - 1} fab rows, all quote-needed, "
          f"no CAD claimed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
