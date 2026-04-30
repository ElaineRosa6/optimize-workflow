#!/usr/bin/env python3
"""Propose editable zones from a DOCX template map without template-specific rules."""

from __future__ import annotations

import argparse

from docx_common import read_json, write_json


def score_node(node: dict) -> tuple[int, list[str]]:
    score = 0
    reasons = []
    tags = set(node.get("tags", []))
    if "placeholder" in tags:
        score += 80
        reasons.append("contains placeholder-like marker")
    if "blank" in tags and node.get("kind") == "table_cell_paragraph":
        score += 55
        reasons.append("blank table cell paragraph")
    if node.get("kind") == "table_cell_paragraph" and node.get("cell_index", 0) > 0:
        score += 20
        reasons.append("non-label table cell")
    if "label" in tags or "template_instruction" in tags:
        score -= 60
        reasons.append("looks like fixed label or instruction")
    if len(node.get("normalized_text", "")) > 240:
        score += 15
        reasons.append("substantive body text")
    return score, reasons


def propose(template_map: dict) -> dict:
    zones = []
    for node in template_map.get("text_nodes", []):
        score, reasons = score_node(node)
        if score >= 40:
            zones.append({
                "target_id": node["id"],
                "confidence": "high" if score >= 70 else "medium",
                "score": score,
                "text_preview": node.get("normalized_text", "")[:120],
                "reasons": reasons,
            })
    return {"source": template_map.get("source"), "editable_zones": zones, "requires_user_confirmation": not zones}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("template_map")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    write_json(args.out, propose(read_json(args.template_map)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
