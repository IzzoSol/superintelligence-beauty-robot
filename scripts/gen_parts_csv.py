#!/usr/bin/env python3
"""Generate public/api/parts.csv from public/api/parts.json.

Our own export for ordering/quoting: one row per recommended part line.
No prices are published (get dated supplier quotes); no microphone is
in the build. Credits: SI-01 created by Tetsuo (@tetsuoai); AgenC
(@a_g_e_n_c) also credited.
"""
import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "public" / "api" / "parts.json"
DST = ROOT / "public" / "api" / "parts.csv"
FIELDS = ["subsystem", "part", "part_number", "supplier", "supplier_url",
          "material", "qty", "status", "link_type"]


def main() -> int:
    data = json.loads(SRC.read_text())
    parts = data["parts"]
    for p in parts:
        if "microphone" in p["part"].lower():
            print("FAIL: microphone row present; mic is out of the build")
            return 1
        missing = [f for f in ("subsystem", "part", "qty", "status")
                   if f not in p]
        if missing:
            print(f"FAIL: {p.get('part')!r} missing fields {missing}")
            return 1
    with DST.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for p in parts:  # optional fields (e.g. supplier_url) -> blank
            w.writerow({f: ("" if p.get(f) is None else p.get(f, ""))
                        for f in FIELDS})
    pending = sum(1 for p in parts if p["status"] == "Pending supplier quote")
    print(f"wrote {DST.relative_to(ROOT)}: {len(parts)} part lines, "
          f"qty sum {sum(p['qty'] for p in parts)}, {pending} pending quote")
    return 0


if __name__ == "__main__":
    sys.exit(main())
