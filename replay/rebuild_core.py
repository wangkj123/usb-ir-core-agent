"""Replay drawing the Core sheet from its reviewed electrical records."""

import argparse
import hashlib
import json
from pathlib import Path

NOTES = (
    (570, -804, 10, "USB VBUS 直接供电，5 V 接 U1-31"),
    (570, -788, 10, "U1-32 为内部 3.3 V，仅供去耦和 BOOT 偏置"),
    (570, -772, 10, "断电后装上 JP1，插 USB 进入原厂 Boot。正常运行取下跳线帽。"),
)
HEADINGS = (
    (80, -807, 26, "N32S032 核心与 USB"),
    (80, -768, 12, "国密算法开发板 · 核心电路"),
    (80, -716, 15, "安全芯片与接口网络"),
    (80, -489, 15, "USB 输入及保护"),
    (690, -489, 15, "内部电源去耦"),
    (80, -379, 15, "供电去耦"),
    (80, -315, 15, "启动与唤醒偏置"),
    (700, -315, 15, "USB Boot 跳线"),
)


def parse(line):
    head, payload = line.removesuffix("|").split("||", 1)
    return json.loads(head), json.loads(payload) if payload else None


def render_text(template, index, spec, emphatic):
    x, y, size, value = spec
    header = {"type": "TEXT", "id": hashlib.sha256(
        f"usb-core-replay-heading-{index}".encode("ascii")).hexdigest()[:16]}
    body = {**template, "x": x, "y": y, "fontSize": size,
            "fontWeight": emphatic, "fillColor": "#18486A" if emphatic else "#314254",
            "color": "#18486A" if emphatic else "#314254", "value": value}
    return "|".join((json.dumps(header, separators=(",", ":")), "",
                     json.dumps(body, ensure_ascii=False, separators=(",", ":")), ""))


def build(source, layout_only):
    result, baseline, current = [], [], []
    section = None
    texts = []
    wires = 0
    insertion = None
    groups = wire_ids(source) if layout_only else set()
    for line in source.splitlines():
        if not line:
            continue
        header, payload = parse(line)
        kind = header["type"]
        if kind == "DOCHEAD":
            if section == "SCH_PAGE" and insertion is None:
                insertion = len(result)
            section = payload["docType"]
        if section == "SCH_PAGE" and kind == "TEXT":
            texts.append(payload)
            continue
        if section == "SCH_PAGE":
            baseline.append(line)
            if kind == "WIRE" and payload:
                wires += 1
            is_wire = kind in ("WIRE", "LINE") or (
                kind == "ATTR" and payload and payload.get("parentId") in groups)
            if layout_only and is_wire:
                continue
            current.append(line)
        result.append(line)
    assert wires == 61 and len(texts) in (3, len(NOTES) + len(HEADINGS))
    if not layout_only:
        assert current == baseline
    if insertion is None:
        insertion = len(result)
    labels = [render_text(texts[0], i, spec, i >= len(NOTES))
              for i, spec in enumerate(NOTES + HEADINGS)]
    result[insertion:insertion] = labels
    return "\n".join(result) + "\n", wires


def wire_ids(source):
    ids = set()
    doc = None
    for line in source.splitlines():
        if not line:
            continue
        head, payload = parse(line)
        if head["type"] == "DOCHEAD":
            doc = payload["docType"]
        if doc == "SCH_PAGE" and head["type"] == "WIRE":
            ids.add(head["id"])
    return ids


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--layout-only", action="store_true")
    args = parser.parse_args()
    if args.source.resolve() == args.target.resolve():
        parser.error("choose a separate output path")
    original = args.source.read_text(encoding="utf-8-sig")
    generated, count = build(original, args.layout_only)
    args.target.parent.mkdir(parents=True, exist_ok=True)
    args.target.write_text(generated, encoding="utf-8", newline="\n")
    print(json.dumps({"stage": "layout-only" if args.layout_only else "complete",
                      "wire_groups": 0 if args.layout_only else count,
                      "source_wire_groups": count,
                      "output_sha256": hashlib.sha256(generated.encode("utf-8")).hexdigest()}))
