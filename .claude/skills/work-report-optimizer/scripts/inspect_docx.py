#!/usr/bin/env python3
"""Create a template map for an arbitrary DOCX file."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx_common import NS, iter_body_paragraphs, load_xml_from_docx, norm_text, package_manifest, paragraph_style, paragraph_text, table_shapes, write_json

PLACEHOLDER_RE = re.compile(r"(\{\{[^{}]+\}\}|\[[^\[\]]{1,40}\]|_{3,}|请.{0,8}(填写|补充|输入))")


def classify(text: str) -> list[str]:
    tags = []
    cleaned = norm_text(text)
    if not cleaned:
        tags.append("blank")
    if PLACEHOLDER_RE.search(text or ""):
        tags.append("placeholder")
    if len(cleaned) <= 12 and cleaned.endswith(("：", ":")):
        tags.append("label")
    if len(cleaned) <= 40 and any(word in cleaned for word in ["说明", "注意", "填报", "模板"]):
        tags.append("template_instruction")
    return tags


def inspect(docx_path: str) -> dict:
    root = load_xml_from_docx(docx_path, "word/document.xml")
    if root is None:
        raise ValueError("DOCX missing word/document.xml")

    text_nodes = []
    for item in iter_body_paragraphs(root):
        text = paragraph_text(item["element"])
        node = {key: value for key, value in item.items() if key != "element"}
        node.update({
            "text": text,
            "normalized_text": norm_text(text),
            "style": paragraph_style(item["element"]),
            "tags": classify(text),
            "text_hash": __import__("hashlib").sha256(text.encode("utf-8")).hexdigest(),
        })
        text_nodes.append(node)

    manifest = package_manifest(docx_path)
    return {
        "source": str(docx_path),
        "text_nodes": text_nodes,
        "tables": table_shapes(root),
        "package_manifest": manifest,
        "counts": {
            "text_nodes": len(text_nodes),
            "tables": len(table_shapes(root)),
            "media": len(manifest["media"]),
            "headers": len(manifest["headers"]),
            "footers": len(manifest["footers"]),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("docx")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        write_json(args.out, inspect(args.docx))
    except Exception as exc:
        print(f"inspect_docx failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
