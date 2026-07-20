# 工作流模式：flow_first 与 strict

## 定位

Agent 只提供两种正式工作流模式：

- `flow_first`：默认模式。优先形成可审阅的完整草案和问题清单，在非安全性阶段使用 best-effort 恢复；
- `strict`：失败关闭模式。任何阶段的结构合同或质量 Gate 未通过时立即停止，适合冻结验收和严格回归。

`best-effort` 不是第三种模式，而是 `flow_first` 内部使用的降级策略。每次降级都会写入 `run.json` 的 `best_effort.events`、Run Warning 和 `manifest.json`，不会伪装成正常模型结果或真实外部成功。

## 选择模式

默认运行：

```bash
python -m patent_agent run \
  --case local_cases/my_case
```

显式严格运行：

```bash
python -m patent_agent run \
  --workflow-mode strict \
  --case local_cases/my_case
```

也可以在 `config.yaml` 中配置：

```yaml
workflow:
  mode: flow_first
```

或者设置 `PATENT_AGENT_WORKFLOW_MODE=flow_first|strict`。CLI 参数优先于环境变量和配置文件。模式在新建 Run 时持久化，Resume 继续使用原 Run 的模式，不能中途静默切换。

## 两种模式对比

| 场景 | `flow_first`（默认） | `strict` |
|---|---|---|
| 候选专利点数量 | 接受 1–5 个；模型失败时生成 1 个最小候选供人工选择 | 必须为 3–5 个，否则停止 |
| CNIPA 检索词数量 | 接受 1–8 个；失败时从选定专利点生成 1 个最小检索词 | 必须为 2–8 个，否则停止 |
| CNIPA 全部查询失败 | 保存每条真实失败证据，不使用 Fixture，以“无可比较记录”继续 | 返回检索错误并停止 |
| 差异分析合同失败 | 从选定专利点生成保守分析；比较统一标记待人工核对 | 停止 |
| 交底书预览失败 | 从选定专利点和目标特征生成最小预览 | 停止 |
| 结构化交底书失败 | 先执行一次缺字段恢复；仍失败时保留有效字段并补齐最小章节 | 一次恢复仍失败后停止 |
| Claim Plan 失败 | 生成仅含最小方法独立项规划的 Plan | 停止 |
| Claims 生成失败 | 根据 Claim Plan 确定性生成最小权利要求 | 停止 |
| Claim Validation 首次失败 | 保存首次报告，按 Claim Plan 重建后再校验一次 | 立即停止 |
| DOCX 可选导出失败 | 保留 JSON/Markdown 并以 Warning 完成 | 行为相同 |
| 结果分类 | 使用过降级时包含 `best_effort` 和 `quality_warning` | 通过全部 Gate 后按正式/Fixture 状态分类 |
| 适用场景 | 日常真实材料试跑、流程联调、先形成可审阅草案 | 交付冻结、合同回归、严格验收 |

## 两种模式都不会放宽的硬边界

以下内容不是“质量偏好”，不能为了跑通而降级：

- 输入材料为空或低于最低有效字符阈值；
- Run 输入快照缺失、被修改或路径越界；
- 人工选择不存在的专利点，或者同时选择多个专利点；
- API Key、完整 Prompt、完整敏感材料进入日志或受跟踪产物；
- Fixture 被表述为真实 CNIPA 结果；
- 交底书或权利要求包含无法追溯的专利号、链接、无来源实测数值或确定法律结论；
- best-effort 重建后的权利要求仍未通过最低结构校验；
- `docx_required: true` 时 DOCX 导出失败。

`flow_first` 保证的是“在安全边界内尽可能形成完整草案”，不是无条件返回成功，也不代表草案具备专业代理人最终质量。

## best-effort 当前证据

当发生降级时：

- `run.json.workflow_mode` 固定为 `flow_first`；
- `run.json.best_effort.used` 为 `true`；
- `run.json.best_effort.events` 记录阶段、失败类型和采用的降级方法；
- `warnings` 明确说明发生过降级；
- `manifest.json.classification` 包含 `best_effort` 和 `quality_warning`；
- 真实 CNIPA 全失败仍保持 `search_mode=real_cnipa`、`search_status=failed`，记录列表为空，不自动替换为 Fixture；
- Claim Validation 首次失败时额外保留 `artifacts/claim_validation_initial.json`。

## best-effort 待优化

本节记录模式内部的待优化能力；跨模式的正式优先级和已完成 Gate 以[当前后续优先级](FUTURE_IMPROVEMENTS.md#当前后续优先级)为准。当前已生成交底书章节与 Claim–Evidence 人工审核包、Claims 专业质量确定性门禁，并支持独立、带 Hash 的外部审核记录；Runner 外的 DOCX 逐页 QA 已实现，自动语义支撑判断、细粒度降级和阶段级策略配置仍未实施。

1. **字段级材料支撑**：技术问题、技术方案、有益效果和实施方式已记录候选材料位置、稳定段落 ID 与源文件 Hash；候选定位仍不自动判定语义支撑，需人工确认。
2. **更细的降级等级**：目前统一标记 `best_effort`；后续可区分 `minor_repair`、`partial_draft` 和 `minimum_skeleton`。
3. **受限的模型修复轮次**：当前部分阶段直接进入确定性降级；后续可增加最多一次、只针对结构错误的模型修复，并保留调用与 Hash 证据。
4. **Claim 类型推断**：最小 Claim Plan 默认方法类型；后续应根据材料可靠区分方法、系统、装置、存储介质和程序产品。
5. **从属项层级优化**：当前已阻断引用编号不一致、保护主题漂移和没有新增限定的从属项；多套宽窄保护方案与更细保护梯度仍需专业审核。
6. **Claim–Evidence 语义裁决**：当前逐 feature 审核包提供候选材料位置、解析文本行号和 Hash，但词面定位不判断 `SUPPORTED/PARTIAL/UNSUPPORTED`，仍需人工逐项确认。
7. **差异分析质量**：有检索记录但模型分析失败时，目前只对首条记录形成保守 `uncertain` 比较；后续应覆盖全部相关记录并提供人工核对队列。
8. **真实案例统计**：完整流程稳定后，再用少量脱敏真实 Case 记录完成/阻断阶段、修复使用情况、外部失败和人工修改量；不得重复运行后只保留最好结果。
9. **DOCX 跨平台一致性**：当前已有字体回退、逐页渲染、自动规则和 GPT/人工复核合同；仍不保证 Word/WPS、Windows 与不同字体组合的视觉一致性。
10. **恢复策略配置**：后续可按阶段配置“允许降级/必须严格”，而不是只提供全局模式。

这些优化不得改变真实与 Fixture 的证据边界，也不得把不完整草案升级为法律意见或可直接提交的最终申请文件。
