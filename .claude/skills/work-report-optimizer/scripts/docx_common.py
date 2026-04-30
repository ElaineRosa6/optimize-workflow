#!/usr/bin/env python3
"""Shared DOCX helpers for template-preserving workflows."""

from __future__ import annotations

import hashlib
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
TEXT_TAG = "{%s}t" % NS["w"]


def read_json(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: str | Path, data: dict) -> None:
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def norm_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def load_xml_from_docx(docx_path: str | Path, member: str) -> ET.Element | None:
    with zipfile.ZipFile(docx_path) as zf:
        if member not in zf.namelist():
            return None
        return ET.fromstring(zf.read(member))


def paragraph_text(paragraph: ET.Element) -> str:
    return "".join(node.text or "" for node in paragraph.findall(".//w:t", NS))


def paragraph_style(paragraph: ET.Element) -> str | None:
    node = paragraph.find("./w:pPr/w:pStyle", NS)
    if node is None:
        return None
    return node.attrib.get("{%s}val" % NS["w"])


def set_paragraph_text(paragraph: ET.Element, value: str) -> None:
    text_nodes = paragraph.findall(".//w:t", NS)
    if not text_nodes:
        return
    text_nodes[0].text = value
    for node in text_nodes[1:]:
        node.text = ""


def iter_body_paragraphs(root: ET.Element):
    body = root.find("w:body", NS)
    if body is None:
        return
    block_index = 0
    table_index = 0
    standalone_index = 0
    for block in list(body):
        if block.tag == "{%s}p" % NS["w"]:
            yield {
                "id": f"p:{standalone_index}",
                "kind": "paragraph",
                "element": block,
                "block_index": block_index,
                "paragraph_index": standalone_index,
            }
            standalone_index += 1
        elif block.tag == "{%s}tbl" % NS["w"]:
            for row_index, row in enumerate(block.findall("w:tr", NS)):
                for cell_index, cell in enumerate(row.findall("w:tc", NS)):
                    for para_index, para in enumerate(cell.findall("w:p", NS)):
                        yield {
                            "id": f"tbl:{table_index}:r:{row_index}:c:{cell_index}:p:{para_index}",
                            "kind": "table_cell_paragraph",
                            "element": para,
                            "block_index": block_index,
                            "table_index": table_index,
                            "row_index": row_index,
                            "cell_index": cell_index,
                            "paragraph_index": para_index,
                        }
            table_index += 1
        block_index += 1


def table_shapes(root: ET.Element) -> list[dict]:
    shapes = []
    body = root.find("w:body", NS)
    if body is None:
        return shapes
    table_index = 0
    for block in list(body):
        if block.tag != "{%s}tbl" % NS["w"]:
            continue
        rows = block.findall("w:tr", NS)
        shapes.append({
            "table_index": table_index,
            "rows": len(rows),
            "cells_per_row": [len(row.findall("w:tc", NS)) for row in rows],
        })
        table_index += 1
    return shapes


def package_manifest(docx_path: str | Path) -> dict:
    with zipfile.ZipFile(docx_path) as zf:
        names = zf.namelist()
        media = {name: sha256_bytes(zf.read(name)) for name in names if name.startswith("word/media/")}
        headers = {name: sha256_bytes(zf.read(name)) for name in names if name.startswith("word/header")}
        footers = {name: sha256_bytes(zf.read(name)) for name in names if name.startswith("word/footer")}
        rels = {name: sha256_bytes(zf.read(name)) for name in names if name.startswith("word/_rels/")}
    return {"media": media, "headers": headers, "footers": footers, "rels": rels}


def find_target(root: ET.Element, target_id: str) -> ET.Element | None:
    for item in iter_body_paragraphs(root):
        if item["id"] == target_id:
            return item["element"]
    return None


def write_docx_with_document_xml(input_docx: str | Path, output_docx: str | Path, document_xml: bytes) -> None:
    with zipfile.ZipFile(input_docx, "r") as zin:
        with zipfile.ZipFile(output_docx, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "word/document.xml":
                    zout.writestr(item, document_xml)
                else:
                    zout.writestr(item, zin.read(item.filename))
