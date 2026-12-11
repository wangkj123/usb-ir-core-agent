import json
import tempfile
import unittest
from pathlib import Path
from shutil import copytree
from coreboard import DEFAULT, pcb_file, run

class EngineeringCases(unittest.TestCase):
    def test_schematic_changed_or_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "board"
            copytree(DEFAULT.parent, root)
            sheet = next(root.rglob("Headers.esch2"))
            with sheet.open("a", encoding="utf8") as stream:
                stream.write("\n")
            for issue in ("schematic changed", "schematic sheet missing"):
                result = run(root / DEFAULT.name, "uart")
                self.assertFalse(result["ok"])
                self.assertEqual(result["contacts"], [])
                self.assertTrue(any(issue in message for message in result["issues"]))
                if sheet.exists():
                    sheet.unlink()

    def test_usb(self):
        result = run(DEFAULT, "usb")
        self.assertTrue(result["ok"], result["issues"])
        self.assertEqual(result["contacts"][:4], ["J1.1 = VBUS", "J1.2 = USB_DM", "J1.3 = USB_DP", "J1.4 = GND"])

    def test_uart_and_header(self):
        for mode in ["uart", "header"]:
            result = run(DEFAULT, mode)
            self.assertTrue(result["ok"], result["issues"])
            self.assertIn("GPIO22 / UART0_TX", result["contacts"][0])
            self.assertIn("GPIO23 / UART0_RX", result["contacts"][1])

    def test_solder(self):
        result = run(DEFAULT, "solder")
        self.assertTrue(result["ok"], result["issues"])
        self.assertIn("J3.14 = VBUS", result["contacts"][2])
        self.assertIn("J3.15 = GND", result["contacts"][3])
        self.assertEqual(result["ir_resistors"], {"R26":"220Ω", "R27":"1kΩ"})

    def test_miswired_usb_pad(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)/"copy"
            copytree(DEFAULT.parent,root)
            project = root/DEFAULT.name
            pcb = pcb_file(project)
            lines = pcb.read_text(encoding="utf8").splitlines()
            for index,line in enumerate(lines):
                if line.startswith('{"type":"PAD_NET"') and '"padNet":"USB_DP"' in line:
                    lines[index] = line.replace('"padNet":"USB_DP"','"padNet":"USB_DM"')
                    break
            else:
                self.fail("test requires a USB data pad")
            pcb.write_text("\n".join(lines)+"\n",encoding="utf8")
            result = run(project, "usb")
            self.assertFalse(result["ok"])
            self.assertTrue(any("expected USB_DP, found USB_DM" in line for line in result["issues"]))
            self.assertFalse(result["contacts"])
