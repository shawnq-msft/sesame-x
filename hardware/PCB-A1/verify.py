"""Run KiCad checks and compare its exported connectivity with the A1 review data."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
cli = sys.argv[1] if len(sys.argv) > 1 else "kicad-cli"


def run(*args):
    subprocess.run([cli, *args], cwd=root, check=True)


def require(condition, message):
    if not condition:
        raise SystemExit(message)


with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    run("sch", "erc", "--exit-code-violations", "-o", out / "erc.rpt", "Sesame.kicad_sch")
    run("pcb", "drc", "--exit-code-violations", "--all-track-errors", "--refill-zones",
        "--schematic-parity", "-o", out / "drc.rpt", "Sesame.kicad_pcb")
    run("sch", "export", "netlist", "--format", "kicadxml", "-o", out / "board.xml",
        "Sesame.kicad_sch")
    doc = ET.parse(out / "board.xml")

pins = {}
for net in doc.findall("nets/net"):
    name = net.attrib["name"]
    for node in net.findall("node"):
        key = node.attrib["ref"], node.attrib["pin"]
        require(key not in pins, f"Duplicate node: {key}")
        pins[key] = "-" if name.startswith("unconnected-(") else name

with (root / "Pins.csv").open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.reader(stream))[1:]
    expected = {(ref, signal if ref == "J2" else pin): net for ref, _, pin, signal, net in rows}
require(len(rows) == len(expected), "Duplicate pin in Pins.csv")
require(pins == expected, f"Pin mismatch: {pins.items() ^ expected.items()}")

dnp = {c.attrib["ref"] for c in doc.findall("components/comp")
       if c.find("property[@name='dnp']") is not None}
require({"F1", "R22"} <= dnp, "Battery fuse and charge-enable link must remain DNP")
with (root / "BOM-5.csv").open(encoding="utf-8-sig", newline="") as stream:
    counts = {r[0]: int(r[4]) for r in list(csv.reader(stream))[1:]}
for ref in ("F1", "R22"):
    require(counts.get(ref) == 0, f"{ref} must have zero assembly quantity")
for i in range(8):
    ref = f"J{i + 5}"
    channel = f"PWM{i}"
    rail = "V5A" if i < 4 else "V5B"
    require([pins[ref, pin] for pin in "123"] == ["GND", rail, channel], f"Check {ref}")
    require(pins["U7", str(6 + i)] == channel, f"Check PCA9685 channel {i}")
for ref, values in {"Q1": ["VBUS", "GND", "RUN"], "Q3": ["RUN", "GND", "OE_N"],
                    "F1": ["BAT_IN", "PACK"], "R22": ["CHG_REQ", "CHG_GATE"]}.items():
    require(all(pins[ref, str(i)] == n for i, n in enumerate(values, 1)), f"Check {ref}")
require(pins["U5", "1"] == pins["U6", "1"] == "RUN" and pins["U7", "23"] == "OE_N",
        "Check servo inhibit wiring")
print(f"PASS: {len(pins)} pins, {len(set(pins.values()) - {'-'})} nets. No hardware tested.")
