"""Export the USB IR Core skill and its runnable resources to a portable ZIP."""

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
SKILL = Path(".agents/skills/usb-ir-core")
RESOURCES = (
    "LICENSE.md",
    "requirements.txt",
    "cases.py",
    "coreboard.py",
    "interface_check.py",
    "gm_sdk.py",
    "link_demo.py",
    "docs/sdk.md",
    "docs/interface-acceptance.md",
    "evidence/uart.csv",
    "hardware/reference-netlist.json",
    "hardware/sheet-baseline.json",
    "hardware/assembly-rules.json",
    "hardware/lamp-sheet-baseline.json",
    "hardware/usb-ir-core/USB-IR-Core.eprj3",
    "hardware/usb-ir-core/pcb/USB-IR-Core.epcb2",
    "hardware/usb-ir-core/sch/USB-IR/Core.esch2",
    "hardware/usb-ir-core/sch/USB-IR/Headers.esch2",
    "hardware/usb-ir-core/sch/USB-IR/IR-Receiver.esch2",
    "hardware/usb-ir-core/sch/USB-IR/IR-Emitter.esch2",
    "practice/design.json",
    "practice/BreathingLight/BreathingLight.eprj3",
    "practice/BreathingLight/pcb/PCB1.epcb2",
    "practice/BreathingLight/sch/Lamp/Power_and_light.esch2",
    "replay/verify_interfaces.py",
    "tests/test_coreboard.py",
    "tests/test_gm_sdk.py",
    "tests/test_secure_link.py",
)


def write_bundle(target):
    files = [("usb-ir-core/SKILL.md", SKILL / "SKILL.md")]
    files.extend((f"usb-ir-core/resources/{name}", Path(name)) for name in RESOURCES)
    entries = [(name, (ROOT / source).read_bytes()) for name, source in files]
    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as archive:
        for name, contents in entries:
            contents = contents.replace(b"\r\n", b"\n")
            info = ZipInfo(name)
            archive.writestr(info, contents, compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "generated/usb-ir-core-skill.zip")
    args = parser.parse_args()
    write_bundle(args.output)
    print(args.output)
