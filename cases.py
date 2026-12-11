"""Reproducible installation and fault-injection examples. Run from any directory."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

from coreboard import DEFAULT, run


def example(case):
    if case in ("usb", "uart", "header", "solder"):
        result = run(DEFAULT, case)
        return result, result["ok"]
    if case == "changed-sheet":
        with TemporaryDirectory() as folder:
            project = Path(folder) / "board"
            copytree(DEFAULT.parent, project)
            sheet = next(project.rglob("Headers.esch2"))
            with sheet.open("a", encoding="utf8") as stream:
                stream.write("\n")
            result = run(project / DEFAULT.name, "uart")
            return result, (not result["ok"] and not result["contacts"]
                            and any("Headers: schematic changed" in issue for issue in result["issues"]))
    from link_demo import Receiver, Sender
    key = os.urandom(16)
    tx, rx = Sender(key), Receiver(key)
    payload = b"\x00Infrared UART\xff"
    frame = tx.encode(payload)
    bad_frame = frame[:-1] + bytes([frame[-1] ^ 1])
    def rejection(record):
        try:
            rx.decode(record)
        except ValueError as err:
            return str(err)
        return "accepted"
    tamper = rejection(bad_frame)
    decoded = rx.decode(frame)
    replay = rejection(frame)
    result = {"mode": "SM4-GCM host loopback", "payload_hex": decoded.hex(),
              "record_bytes": len(frame), "tamper": tamper, "replay": replay}
    return result, decoded == payload and tamper == "authentication failed" and replay == "duplicate or out-of-order record"


def export_contacts(mode, target):
    result = run(DEFAULT, mode)
    if not result["ok"]:
        raise ValueError("Wiring withheld: " + ", ".join(result["issues"]))
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(("assembly", "connection_or_requirement"))
    writer.writerows((mode, contact) for contact in result["contacts"])
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(out.getvalue().encode("utf-8-sig"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("usb", "uart", "header", "solder", "changed-sheet", "secure-link"))
    parser.add_argument("--csv", type=Path, help="Export an installation worksheet for a wiring case")
    args = parser.parse_args()
    result, passed = example(args.case)
    if args.csv:
        if args.case not in ("usb", "uart", "header", "solder"):
            parser.error("--csv requires a wiring case")
        export_contacts(args.case, args.csv)
    print(json.dumps({"case_passed": passed, "result": result}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if passed else 1)
