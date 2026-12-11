"""Read an EasyEDA .eprj3 folder project and check an explicit assembly variant."""

import argparse
import csv
import json
from pathlib import Path
import sys

from coreboard import ROOT, check_sheets, components, mismatches, pcb_file

DEFAULT_RULES = ROOT / "hardware/assembly-rules.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def reviewed_netlist(path, representation):
    source = load(path)
    if representation == "reference-netlist":
        return source
    if representation == "design-parts":
        return {part["id"]: {"pins": {pin: "" if net == "NC" else net
                                    for pin, net in part["pins"].items()}}
                for part in source["parts"]}
    raise ValueError(f"Unknown rule source format: {representation}")


def verify(project, board_id, variant, rules_path=DEFAULT_RULES):
    result = {"ok": False, "board": board_id, "variant": variant, "issues": [], "contacts": [],
              "scope": "Read-only comparison of reviewed design pin assignments"}
    try:
        rules = load(rules_path)["boards"][board_id]
        if not variant or variant not in rules["variants"]:
            raise ValueError("Choose a reviewed assembly variant: " + ", ".join(rules["variants"]))
        assembly = rules["variants"][variant]
        if not assembly["contacts"] or not assembly["notes"]:
            raise ValueError("Assembly contacts or constraints missing")
        source = rules["netlist"]
        expected = reviewed_netlist(rules_path.parent / source["path"], source["format"])
        actual = components(pcb_file(project))
        issues = check_sheets(project, rules_path.parent / rules["sheet_baseline"])
        issues.extend(mismatches(actual, expected, rules["value_checks"]))
        contacts = []
        for row in assembly["contacts"]:
            ref, pin, net, role = row
            observed = actual.get(ref, {}).get("pins", {}).get(pin)
            if observed != net:
                issue = f"{ref}.{pin}: expected {net}, found {observed}"
                if issue not in issues:
                    issues.append(issue)
            contacts.append({"connector": ref, "pin": pin, "net": net, "role": role})
        result.update({"ok": not issues, "issues": issues, "contacts": [] if issues else contacts,
                       "notes": assembly["notes"], "review_reference": rules["review_reference"],
                       "components": len(actual), "pads": sum(len(part["pins"]) for part in actual.values())})
    except (OSError, ValueError, KeyError, TypeError) as error:
        result["issues"] = [str(error)]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--board", required=True, choices=("n32s032", "breathing-light"))
    parser.add_argument("--variant")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    result = verify(args.project, args.board, args.variant)
    if result["ok"] and args.csv:
        destination = args.csv.resolve()
        if destination.suffix.lower() != ".csv" or destination.is_relative_to(args.project.resolve().parent):
            parser.error("choose a CSV destination outside the input project folder")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=("board", "variant", "connector", "pin", "net", "role"))
            writer.writeheader()
            context = {"board": result["board"], "variant": result["variant"]}
            writer.writerows({**context, **contact} for contact in result["contacts"])
            writer.writerows({**context, "role": note} for note in result["notes"])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
