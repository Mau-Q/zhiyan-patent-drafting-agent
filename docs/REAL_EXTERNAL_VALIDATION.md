# 真实外部能力验收记录

## 验收结论

2026-07-19 在 Windows 11、原生 CPython 3.13.3 环境完成一次非敏感虚构 Demo 的真实端到端验收。最终 Run `20260719115206-841ec752` 使用真实 Qwen 和 vendored CNIPA Patent Gazette 工具，未授权或使用 Fixture，状态为 `completed_with_warnings`，具备生成干净源码交付包的条件。

本记录只保存脱敏结论。`.env`、API Key、Run、完整模型请求/响应、检索页面和生成文书不进入交付归档。

## 外部能力证据

- Qwen OpenAI-compatible smoke 成功，模型为 `qwen-plus`。
- CNIPA 高覆盖 smoke 查询成功返回 3 条带真实公开号、摘要和 CNIPA 来源链接的记录。
- 完整 Run 的 Qwen 状态为 `passed`。
- 完整 Run 的检索模式为 `real_cnipa`，聚合状态为 `partial_with_records`。
- 6 条完整流程查询的状态为 3 条 `success`、2 条 `zero_results`、1 条 `tool_error`，去重后形成 7 条可比较记录。
- `fixture_fallback_authorized=false`，Manifest 和 Run 均未出现 Fixture 分类。

CNIPA 部分失败和零结果只作为检索限制保存，不形成完整查新、新颖性、创造性、授权或其他法律结论。

## 完整流程证据

流程完成输入快照、真实候选生成、人工选择中断、跨进程恢复、真实 CNIPA 查询、差异分析、结构化交底书、Claim Plan、权利要求、确定性校验和 DOCX 导出。

- 候选事实约束移除 3 处越出案件材料或检索证据的表述，并保存审计报告。
- 基础交底书检查发现无材料依据的定量值后，执行一次确定性移除并重新检查；最终 `passed`。
- 首次 Claims 校验失败后按 Claim Plan 确定性重建一次；最终生成 5 条方法/系统权利要求，校验 `passed`、0 个 Issue。
- Quality Gate 最终为 `passed`，无未解决阻断问题。
- Manifest 中全部声明的 Artifact SHA-256 复算一致。
- `disclosure.docx` ZIP CRC、`python-docx` 打开检查均通过；文件包含 16 个段落。

`completed_with_warnings` 的 Warning 包括 CNIPA 部分检索限制、一次定量值纠正、一次 Claims 重建、字体不可用和未执行逐页视觉 QA。这些 Warning 均已持久化，不属于静默降级。

## 安全复验

- 指定的外部 `.env` 未复制到项目或 Run。
- Run 内 `.env` 文件数量为 0。
- 使用真实 API Key 值对 Run 文本文件执行精确匹配，命中数量为 0。
- 交付包必须继续排除 `.env`、`runs/`、`outputs/`、真实材料、虚拟环境、Node 依赖和浏览器缓存。

## 验收判定

判定为 `REAL_FLOW_PASS_WITH_WARNINGS`，并作为 `1.0.2` 发布证据。该证据证明真实外部能力和 Agent 完整编排路径可用，但不替代专利专业审核、完整查新、DOCX 逐页视觉检查或跨平台矩阵验收。
