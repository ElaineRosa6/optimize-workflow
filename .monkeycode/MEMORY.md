# 用户指令记忆

本文件记录了用户的指令、偏好和教导，用于在未来的交互中提供参考。

## 格式

### 用户指令条目
用户指令条目应遵循以下格式：

[用户指令摘要]
- Date: [YYYY-MM-DD]
- Context: [提及的场景或时间]
- Instructions:
  - [用户教导或指示的内容，逐行描述]

### 项目知识条目
Agent 在任务执行过程中发现的条目应遵循以下格式：

[项目知识摘要]
- Date: [YYYY-MM-DD]
- Context: Agent 在执行 [具体任务描述] 时发现
- Category: [代码结构|代码模式|代码生成|构建方法|测试方法|依赖关系|环境配置]
- Instructions:
  - [具体的知识点，逐行描述]

## 去重策略
- 添加新条目前，检查是否存在相似或相同的指令
- 若发现重复，跳过新条目或与已有条目合并
- 合并时，更新上下文或日期信息
- 这有助于避免冗余条目，保持记忆文件整洁

## 条目

[工作报告优化 skill 的通用模板保真工作流]
- Date: 2026-04-30
- Context: Agent 在执行固定模板套用 skill 改造时发现
- Category: 代码结构
- Instructions:
  - `work-report-optimizer` 的主流程在 `.claude/skills/work-report-optimizer/skill.md`。
  - DOCX 保真处理脚本位于 `.claude/skills/work-report-optimizer/scripts/`，采用“模板地图 -> 可编辑区域 -> change plan -> 写入 -> 校验 -> 审计”的流程。
  - 工作报告评分、行业基准和文风约束位于 `.claude/skills/work-report-optimizer/references/report-optimization-rules.md`，不要把内部估算数字直接写入报告正文。
