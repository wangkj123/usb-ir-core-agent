"""Run the intake review's six cases against the two independent projects."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from coreboard import pcb_file

BOARDS = (
    ("n32s032", "hardware/usb-ir-core/USB-IR-Core.eprj3", "solder", "J2", "8", "GPIO22", "GPIO23"),
    ("breathing-light", "practice/BreathingLight/BreathingLight.eprj3", "battery", "J2", "1", "BAT", "GND"),
)


def inject_wrong_pin(project, ref, pin, old_net, new_net):
    path = pcb_file(project)
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    parent = None
    for line in lines:
        if not line.startswith('{"type":"ATTR"'):
            continue
        _, raw = line.removesuffix("|").split("||", 1)
        if raw:
            attr = json.loads(raw)
            if attr.get("key") == "Designator" and attr.get("value") == ref:
                parent = attr["parentId"]
    changes = 0
    for index, line in enumerate(lines):
        if not line.startswith('{"type":"PAD_NET"'):
            continue
        header, raw = line.removesuffix("|").split("||", 1)
        _, component, number, _ = json.loads(json.loads(header)["id"])
        if component == parent and str(number) == pin and raw:
            entry = json.loads(raw)
            if entry["padNet"] == old_net:
                entry["padNet"] = new_net
                lines[index] = header + "||" + json.dumps(entry, separators=(",", ":")) + "|"
                changes += 1
    assert parent and changes
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test():
    results = []
    for name, location, variant, ref, pin, old_net, new_net in BOARDS:
        source = ROOT / location
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            copy = folder / "board"
            shutil.copytree(source.parent, copy)
            altered = copy / source.name
            inject_wrong_pin(altered, ref, pin, old_net, new_net)
            for case, project, selected in (
                ("normal", source, variant),
                ("wrong-pin", altered, variant),
                ("missing-variant", source, None),
            ):
                csv_path = folder / f"{case}.csv"
                arguments = ["--project", str(project), "--board", name, "--csv", str(csv_path)]
                if selected:
                    arguments += ["--variant", selected]
                command = [sys.executable, "-X", "utf8", str(ROOT / "interface_check.py"), *arguments]
                completed = subprocess.run(command, check=False, capture_output=True, timeout=10)
                output = json.loads(completed.stdout)
                success = case == "normal"
                assert completed.returncode == (0 if success else 1)
                assert output["ok"] is success and bool(output["contacts"]) is success
                assert csv_path.exists() is success
                if case == "wrong-pin":
                    assert f"{ref}.{pin}: expected {old_net}, found {new_net}" in output["issues"]
                if case == "missing-variant":
                    assert "Choose a reviewed assembly variant" in output["issues"][0]
                results.append({"project": location, "board": name, "case": case,
                                "exit": completed.returncode, "csv_created": csv_path.exists(),
                                "result": output})
    return results


if __name__ == "__main__":
    print(json.dumps(test(), ensure_ascii=False, indent=2))
