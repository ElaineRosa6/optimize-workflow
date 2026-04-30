# 变更计划 Schema

变更计划是 AI 和脚本之间的唯一接口。AI 只能生成计划，脚本只能执行计划内变更。

## JSON 格式

```json
{
  "version": "1.0",
  "source_docx": "input.docx",
  "intent": "优化工作报告并保留模板",
  "changes": [
    {
      "target_id": "tbl:0:r:2:c:1:p:0",
      "operation": "replace_text",
      "original_text": "完成系统巡检。",
      "new_text": "完成系统巡检和异常复核，发现并处理相关风险点，保障业务系统稳定运行。",
      "reason": "原文未体现排查和风险处理过程。",
      "source": "原始报告已有工作项；未新增数字。"
    }
  ]
}
```

## 字段规则

- `target_id` 必须来自 `inspect_docx.py` 生成的 `template_map.json`。
- `operation` 只能使用 `replace_text` 或 `append_text`。
- `original_text` 必须与当前 DOCX 节点文本完全一致。
- `new_text` 只能包含已确认事实，不得包含 AI 估算数字。
- `reason` 说明为什么需要修改。
- `source` 说明事实和数字来源。

## 禁止事项

- 不允许使用自然语言描述“把整段优化一下”。
- 不允许生成没有 `target_id` 的变更。
- 不允许修改标题、表头、模板说明、页眉页脚，除非用户明确批准。
- 不允许新增表格行列、图片、章节，除非用户明确批准且脚本支持。
