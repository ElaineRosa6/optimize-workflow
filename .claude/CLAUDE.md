# CLAUDE.md — Work Report Optimizer

## What This Project Is

A Claude Code skill that transforms fixed-template work reports into professional, value-demonstrating documents without breaking the original DOCX template. It solves two problems at once: work value is often under-described, and AI often damages fixed templates when asked to fill or polish them.

## Quick Start

Drop a `.docx` report file into this directory and say:
- "帮我优化这份月报"
- "评价一下这份周报的工作量体现"

The skill auto-triggers via `/work-report-optimizer`.

---

## The Problem

Most work reports fail at their only job: **making the reader understand how much work was actually done**. Common failures:

| Failure | Example |
|---------|---------|
| No numbers | "完成了系统巡检" — 多少台？花了多久？发现了什么？ |
| No process | "完成了数据库迁移" — 调研了几套方案？否定了哪些？为什么选这个？ |
| No hidden work | "处理了线上故障" — 排查花了多久？协调了谁？复盘了吗？ |
| No value context | "完成了安全巡检" — 避免了什么风险？不做的后果是什么？ |
| AI味重写 | 堆砌"赋能""抓手""闭环"等套话，领导一看就知道是AI写的 |

## The Solution

A template-preserving pipeline that reads the original report, maps the DOCX structure, confirms editable zones, evaluates workload, applies a structured change plan, and validates that the optimized `.docx` preserves the original template.

```
原始报告采集 → 模板地图 → 可编辑区域确认 → 工作量评估 → 变更计划 → 脚本写入 → 保真校验 → 输出交付
```

---

## Core Principles

### Non-negotiable

- **数据真实性**：所有数字只有两个来源——原始报告已有 或 用户明确提供。AI 不推断、不估算、不编造
- **模板保真**：AI 只生成结构化变更计划，脚本只修改计划内文本节点，校验不可变区域
- **格式零变更**：仅替换批准区域文字内容，字体、排版、表格、图片完全不变
- **润色不扩写**：不凭空增加原始报告中没有的工作项。有几件事就写几件事
- **反AI味**：不用套话、不堆砌形容词、不强行分点。语气像下属写给直属领导的报告

### Value Demonstration

When optimizing, the AI naturally weaves in these dimensions where applicable:

| Dimension | When to Use | What It Shows |
|-----------|-------------|---------------|
| 难度锚点 | 无现成流程/SOP 的工作 | 这件事不是照着做就行的 |
| 隐性返工 | 有明显迭代/修改的工作 | 不是一遍就过的 |
| 复用/沉淀 | 产出了可复用成果 | 做一次，长期受益 |
| 决策痕迹 | 涉及方案选择/排错的工作 | 有专业判断，不是瞎选的 |

### Writing Style

**Good:**
> 完成数据库迁移项目，评估 3 套方案后选定增量迁移方案（全量迁移和双写方案因停机窗口不适用）。实施后完成数据校验，确认无数据丢失。整理了迁移方案文档，后续同类迁移可直接参照。

**Bad:**
> 通过深入调研和全面分析，秉持精益求精的态度，对数据库迁移进行了全方位优化，赋能团队高效协作，助力业务实现质的飞跃。

---

## What Gets Delivered

After optimization, the user receives:
1. **工作报告评价** — 精简版，挑 2-3 个最重要的问题说
2. **优化版 Word 文档** — 文件名含 `_优化版` 标识，格式与原版完全一致
3. **优化说明** — 简要说明做了哪些优化，为什么
4. **保真校验摘要** — 说明图片、表格、页眉页脚和非计划区域是否保持不变

The workload assessment details (6 dimensions) stay internal. They are used to judge how much work was involved, but not outputted as a separate report.

---

## Supported Industries

The skill auto-identifies the industry from report keywords and adjusts its baseline estimates and weight distributions accordingly:

| Industry | Keywords |
|----------|----------|
| IT/运维 | 服务器、系统、网络、代码、部署、漏洞、巡检 |
| 工程/实施 | 现场、施工、安装、调试、验收、监理 |
| 管理/咨询 | 调研、访谈、规划、方案、评审、战略 |
| 运营/业务 | 客户、工单、数据、报表、流程、指标 |
| 研发/开发 | 需求、架构、编码、测试、评审、重构 |
| 医疗/健康 | 病历、患者、质控、药品、诊断 |
| 教育/培训 | 课程、学员、教学、课件、评估 |
| 金融/财务 | 财务、审计、风险、合规、账务 |
| 法律/合规 | 合同、审核、法律、案件 |
| 市场营销 | 市场、竞品、策划、推广 |
| 人力资源 | 招聘、培训、绩效、薪酬 |
| 公共关系/行政 | 会议、文件、协调、活动、接待 |

See the full skill definition in `skills/work-report-optimizer/skill.md` for detailed baselines, weight tables, and special-case handling.

---

## Project Structure

```
optimize_workflow/
├── .claude/
│   ├── CLAUDE.md                        # This file — operational guide
│   └── skills/
│       └── work-report-optimizer/
│           ├── skill.md                 # Workflow entry and core constraints
│           ├── scripts/                 # DOCX inspect/apply/validate/audit scripts
│           └── references/              # Change plan, preservation, scoring rules
└── README.md                            # Public-facing documentation
```

## Version History

### v3.0 (2026-04-30)
- 通用固定模板保真工作流：不枚举模板类型，先解析模板地图再修改
- 新增 JSON change plan，AI 不直接写 DOCX
- 新增 DOCX 脚本：inspect、editable zone proposal、apply、validate、audit
- 保留工作报告评分机制、行业基准、动态权重和文风约束

### v2.1 (2026-04-22)
- 新增文风约束：反AI味、禁止过度分点、一句话价值体
- 新增数据真实性原则：开放式询问、禁止AI编造数字
- 新增 4 个高价值细节维度：难度锚点、隐性返工、复用/沉淀、决策痕迹
- 新增输出前自检清单
- 精简评价报告：从多段式改为 2-3 条要点
- 工作量评估改为内部使用，不再输出给用户
- 正例反例对比扩充至 3 组

### v2.0 (2026-04-21)
- 12 个行业、70+ 工作类型基准耗时
- 动态权重按工作类型调整
- 特殊情况处理：远程、紧急、特殊产出物

### v1.0 (2026-04-13)
- 初始版本
