#!/usr/bin/env python3
"""Validate that only planned text nodes changed in a DOCX."""

from __future__ import annotations

import argparse
import sys

from docx_common import iter_body_paragraphs, load_xml_from_docx, package_manifest, paragraph_text, read_json, table_shapes, write_json


def text_snapshot(docx_path: str) -> dict[str, str]:
    root = load_xml_from_docx(docx_path, "word/document.xml")
    if root is None:
        raise ValueError("DOCX missing word/document.xml")
    return {item["id"]: paragraph_text(item["element"]) for item in iter_body_paragraphs(root)}


def validate(original_docx: str, modified_docx: str, plan_path: str) -> dict:
    plan = read_json(plan_path)
    planned_ids = {change["target_id"] for change in plan.get("changes", [])}
    before_text = text_snapshot(original_docx)
    after_text = text_snapshot(modified_docx)
    before_root = load_xml_from_docx(original_docx, "word/document.xml")
    after_root = load_xml_from_docx(modified_docx, "word/document.xml")
    before_manifest = package_manifest(original_docx)
    after_manifest = package_manifest(modified_docx)

    failures = []
    if set(before_text) != set(after_text):
        failures.append("text node ids changed")
    for target_id, old_text in before_text.items():
        if target_id not in planned_ids and after_text.get(target_id) != old_text:
            failures.append(f"unplanned text changed: {target_id}")
    if table_shapes(before_root) != table_shapes(after_root):
        failures.append("table structure changed")
    for key in ["media", "headers", "footers"]:
        if before_manifest[key] != after_manifest[key]:
            failures.append(f"{key} changed")

    return {
        "passed": not failures,
        "failures": failures,
        "planned_change_count": len(planned_ids),
        "text_node_count": len(before_text),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("original_docx")
    parser.add_argument("modified_docx")
    parser.add_argument("change_plan")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        result = validate(args.original_docx, args.modified_docx, args.change_plan)
        write_json(args.out, result)
        if not result["passed"]:
            print("validation failed", file=sys.stderr)
            return 1
    except Exception as exc:
        print(f"validate_preservation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
