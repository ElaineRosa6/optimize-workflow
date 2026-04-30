#!/usr/bin/env python3
"""Apply a structured change plan to a DOCX with minimal text-only edits."""

from __future__ import annotations

import argparse
import sys
from xml.etree import ElementTree as ET

from docx_common import find_target, load_xml_from_docx, paragraph_text, read_json, set_paragraph_text, write_docx_with_document_xml


def apply(input_docx: str, plan_path: str, output_docx: str) -> dict:
    plan = read_json(plan_path)
    root = load_xml_from_docx(input_docx, "word/document.xml")
    if root is None:
        raise ValueError("DOCX missing word/document.xml")

    applied = []
    for change in plan.get("changes", []):
        target_id = change["target_id"]
        operation = change.get("operation", "replace_text")
        target = find_target(root, target_id)
        if target is None:
            raise ValueError(f"target not found: {target_id}")
        current = paragraph_text(target)
        expected = change.get("original_text")
        if expected is not None and current != expected:
            raise ValueError(f"original_text mismatch for {target_id}")
        if operation == "replace_text":
            new_text = change.get("new_text", "")
        elif operation == "append_text":
            new_text = current + change.get("new_text", "")
        else:
            raise ValueError(f"unsupported operation: {operation}")
        set_paragraph_text(target, new_text)
        applied.append({"target_id": target_id, "operation": operation})

    document_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    write_docx_with_document_xml(input_docx, output_docx, document_xml)
    return {"applied": applied, "output": output_docx}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_docx")
    parser.add_argument("change_plan")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        result = apply(args.input_docx, args.change_plan, args.out)
        print(result)
    except Exception as exc:
        print(f"apply_change_plan failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
