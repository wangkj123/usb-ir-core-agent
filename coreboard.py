"""Extract and check the USB core's actual PCB connectivity. Python 3.10+."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT = ROOT / "hardware/usb-ir-core/USB-IR-Core.eprj3"
REFERENCE = ROOT / "hardware/reference-netlist.json"
SHEET_REFERENCE = ROOT / "hardware/sheet-baseline.json"

def records(path):
    kind = None
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            head, payload = line.removesuffix("|").split("||", 1)
            head = json.loads(head)
            body = json.loads(payload) if payload else None
        except (ValueError, KeyError) as exc:
            raise ValueError(f"{path.name} record {number}: {exc}") from exc
        if head["type"] == "DOCHEAD":
            kind = body["docType"]
        yield kind, head, body

def components(path):
    state = {}
    library = {}
    doc = ""
    for kind, head, body in records(path):
        if head["type"] == "DOCHEAD":
            doc = body["uuid"]
        if kind == "DEVICE" and head["type"] == "META" and body:
            library[doc] = body.get("attributes", {})
        if kind == "PCB" and head["type"] in {"COMPONENT", "ATTR", "PAD_NET"}:
            key = head["type"], head["id"]
            if body is None:
                state.pop(key, None)
            else:
                state[key] = body
    devices = {ident: {"pins": {}, "value": body.get("attrs", {}).get("Value")}
               for (tag, ident), body in state.items() if tag == "COMPONENT"}
    for (tag, ident), body in state.items():
        if tag == "ATTR" and body["key"] == "Designator" and body["parentId"] in devices:
            devices[body["parentId"]]["ref"] = body["value"]
        if tag == "ATTR" and body["parentId"] in devices and body["key"] in ("Device", "Value"):
            devices[body["parentId"]][body["key"]] = body.get("value")
        if tag == "PAD_NET":
            _, parent, pad, _ = json.loads(ident)
            net = body["padNet"]
            existing = devices[parent]["pins"].setdefault(str(pad), net)
            if existing != net:
                raise ValueError(f"Conflicting networks on pad {pad} of {parent}")
    result = {}
    for item in devices.values():
        ref = item["ref"]
        item["value"] = item.get("Value") or item.get("value") or library.get(item.get("Device"), {}).get("Value")
        if ref in result:
            raise ValueError(f"Duplicate designator {ref}")
        result[ref] = item
    return result

def pcb_file(project):
    profile = json.loads(project.read_text(encoding="utf-8-sig"))["profile"]
    boards = list(profile["pcbs"].values())
    if len(boards) != 1:
        raise ValueError("Select a folder project containing one PCB")
    path = (project.parent / "pcb" / (boards[0]["title"] + ".epcb2")).resolve()
    if not path.is_relative_to(project.resolve().parent):
        raise ValueError("Invalid PCB path")
    return path

def check_sheets(project, baseline_path=SHEET_REFERENCE):
    """A changed schematic must be reviewed before its frozen netlist can guide wiring."""
    profile = json.loads(project.read_text(encoding="utf-8-sig"))["profile"]
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    issues = []
    if set(profile["sheets"]) != set(baseline):
        issues.append("Schematic sheet set differs from the reviewed board")
    for uid, sheet in profile["sheets"].items():
        schematic = profile["schematics"][sheet["schematic_uuid"]]["name"]
        path = (project.parent / "sch" / schematic / (sheet["title"]+".esch2")).resolve()
        if not path.is_relative_to(project.resolve().parent) or not path.is_file():
            issues.append(f"{sheet['title']}: schematic sheet missing")
            continue
        source = path.read_text(encoding="utf-8-sig").encode("utf-8")
        if hashlib.sha256(source).hexdigest() != baseline.get(uid):
            issues.append(f"{sheet['title']}: schematic changed; re-export and review the reference netlist")
    return issues

def mismatches(board, reference, value_checks=("R26", "R27")):
    issues = []
    for ref in sorted(board.keys() | reference.keys()):
        if ref not in board or ref not in reference:
            issues.append(f"{ref}: component set differs")
            continue
        actual, expected = board[ref]["pins"], reference[ref]["pins"]
        for pin in sorted(actual.keys() | expected.keys()):
            if actual.get(pin) != expected.get(pin) or pin not in actual or pin not in expected:
                issues.append(f"{ref}.{pin}: expected {expected.get(pin)}, found {actual.get(pin)}")
    for ref in value_checks:
        if ref in board and board[ref]["value"] != reference[ref]["value"]:
            issues.append(f"{ref}: expected {reference[ref]['value']}, found {board[ref]['value']}")
    return issues

def contact(board, ref, pin):
    return f"{ref}.{pin} = {board[ref]['pins'][str(pin)]}"

def wiring(board, mode):
    if mode == "usb":
        return [contact(board, "J1", p) for p in (1, 2, 3, 4)] + ["Supply from USB only"]
    uart = [contact(board, "J2", 8) + " / UART0_TX -> host RX",
            contact(board, "J2", 9) + " / UART0_RX <- host TX",
            contact(board, "J3", 14) + " / 5 V input", contact(board, "J3", 15) + " / common ground",
            "3.3 V UART logic; J3.4 is a 3.3 V output; select one supply"]
    if mode == "solder":
        uart.append("Retain these pads on the carrier side after USB removal; verify cut geometry on the assembled variant")
    if mode == "header":
        uart.append("Plug into mating 2 x 15 positions on two rows; verify orientation from pad 1")
    return uart

def run(project, mode, cli=None):
    path = pcb_file(project)
    format_check = None
    if cli:
        proc = subprocess.run([cli, "format", "validate", "--file", str(path), "--lenient", "true",
                               "--max-problems", "3"], capture_output=True, timeout=90)
        envelope = json.loads(proc.stdout.decode("utf-8-sig"))
        details = envelope.get("value", {})
        if proc.returncode or not envelope.get("ok") or not details.get("ok"):
            raise ValueError(f"EDA format check failed: {details.get('problems', envelope.get('error'))}")
        format_check = details["summary"]
    board = components(path)
    expected = json.loads(REFERENCE.read_text(encoding="utf-8"))
    issues = check_sheets(project) + mismatches(board, expected)
    return {"ok": not issues, "mode": mode, "components": len(board),
            "pads": sum(len(c["pins"]) for c in board.values()), "issues": issues,
            "contacts": [] if issues else wiring(board, mode), "format": format_check,
            "ir_resistors": {ref:board.get(ref, {}).get("value") for ref in ("R26","R27")},
            "evidence_scope": "Design pad assignments. Copper continuity, mechanical fit and powered operation require separate checks."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=DEFAULT)
    parser.add_argument("--mode", required=True, choices=["usb", "uart", "header", "solder"])
    parser.add_argument("--cli", help="Optional path to the official EDA executable for format verification")
    args = parser.parse_args()
    try:
        result = run(args.project, args.mode, args.cli)
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as exc:
        result = {"ok":False, "issues":[str(exc)]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
