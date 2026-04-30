#!/usr/bin/env python3
"""Export a concise Markdown audit report for a DOCX change plan."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx_common import read_json


def render(plan: dict, validation: dict) -> str:
    lines = ["# 模板保真变更审计报告", "", "## 校验结果", ""]
    lines.append(f"- Passed: {validation.get('passed')}")
    lines.append(f"- Planned changes: {validation.get('planned_change_count', 0)}")
    failures = validation.get("failures") or []
    if failures:
        lines.append("- Failures: " + "; ".join(failures))
    else:
        lines.append("- Failures: none")
    lines.extend(["", "## 变更清单", ""])
    for index, change in enumerate(plan.get("changes", []), 1):
        lines.append(f"{index}. `{change.get('target_id')}` {change.get('operation', 'replace_text')}")
        lines.append(f"   - Reason: {change.get('reason', '')}")
        lines.append(f"   - Source: {change.get('source', '')}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("change_plan")
    parser.add_argument("validation")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    Path(args.out).write_text(render(read_json(args.change_plan), read_json(args.validation)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
