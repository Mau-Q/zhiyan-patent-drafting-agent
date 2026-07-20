# strict 稳定性确认矩阵

## 当前结论

截至 2026-07-20，3 个结构不同脱敏业务 Case 的目标只完成 `1/3`。仓库只有一个可用于真实业务验收的脱敏 Case；Fictional Demo 已执行真实 Qwen/CNIPA smoke，但不得计入业务 Case 数。

自动 Quality Gate 和 Claim Validation 只能证明结构、依赖、已实现的事实规则及 Artifact 完整性通过，不能替代权利要求逐项材料支撑复核。当前证据已经证明：继续叠加 Prompt 可以降低材料外扩写，但不能可靠消除深层语义强化。

## 矩阵

| 输入 | 性质 | Run | 真实外部状态 | 自动结果 | 人工材料支撑复核 | 计入 3 Case |
|---|---|---|---|---|---|---|
| `c62283c1…` | 脱敏业务 Case，方法+系统 | `20260720102714-c62283c1` | Qwen passed；CNIPA `complete_with_records`，2 条可比较记录；无 Fixture/best-effort | Quality Gate passed；4 Claims；0 Issue；无 Claims 重建；11/11 Hash；DOCX 可打开 | PASS WITH REVIEW：上一 Run 的材料外“忽略标点、执行顺序、短路逻辑”已消失；两条从属项材料有据，但增量保护层次偏弱 | 是，`1/3` |
| `841ec752…` | Fictional Demo，方法+系统 | `20260720103316-841ec752` | Qwen/CNIPA passed；`complete_with_records`；无 Fixture/best-effort | Quality Gate passed；4 Claims；0 Issue | REWORK：Claims 出现材料未写明的“动态门限、加权耦合” | 否 |
| `841ec752…` | 同一 Fictional Demo 修复复验 | `20260720103817-841ec752` | Qwen/CNIPA passed；`complete_with_records`；无 Fixture/best-effort | 在 `basic_disclosure_content_check` 失败 | HARD FAIL：模型增加材料不存在的权重和 30/120 秒冷却时长；定量门禁正确阻断 | 否 |
| `841ec752…` | 同一 Fictional Demo 最终复验 | `20260720104439-841ec752` | Qwen/CNIPA passed；`complete_with_records`；无 Fixture/best-effort | Quality Gate passed；8 Claims；0 Issue；6 条从属复用 Warning；11/11 Hash；DOCX 可打开 | REWORK：无来源定量值已消失，但仍出现材料外“加权、实时、比值和预算定义”；Claim Plan Warning 明确承认“加权”不在 CASE MATERIALS | 否 |
| 待提供 | 第二个脱敏业务 Case | 未运行 | 未运行 | 未运行 | 未运行 | 待补 |
| 待提供 | 第三个脱敏业务 Case | 未运行 | 未运行 | 未运行 | 未运行 | 待补 |

## 已实施的最小修复

- Claim Plan 现在直接接收原始 `CASE MATERIALS`，不再只依赖差异分析和交底书等派生摘要。
- 交底书、Claim Plan 和 Claims Prompt 明确规定：派生摘要不能授权新增技术细节；示例参数只能原值、原标签使用；没有原始材料支撑的限定必须省略。
- 未增加 Schema、模型修复轮次、外部依赖、服务或质量平台；定量、真实性、依赖和安全硬门禁未放宽。

## 冻结边界

- 当前不得表述为“3 Case 稳定性确认完成”或“Prompt 已解决语义支撑”。
- Fictional Demo 只证明另一输入快照下的真实外部编排和失败语义，不证明真实业务稳定性。
- 下一步需要用户提供两个结构不同的脱敏业务 Case；每个 Case 仍需人工选择专利点。
- 若新增 Case 再次出现材料外限定，应基于多 Case 证据单独决定是否实施轻量 Claim–Evidence 支撑合同；不继续无限堆叠 Prompt。
