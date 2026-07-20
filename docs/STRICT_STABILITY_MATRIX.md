# strict 稳定性确认矩阵

## 当前结论

截至 2026-07-20，3 个结构不同的脱敏业务 Case 已完成真实 `strict` 覆盖和项目级材料支撑 Gate，结论为 `3/3 PASS`。两个 REWORK Case 已完成最小修订、零外部调用复验、Agent 逐项材料对照预审和独立 GPT 第二视角复核；项目所有者明确接受独立 GPT 结果作为本项目 Gate 的等效确认。该口径不表示人类专利专业人员已审核，也不构成法律意见。两个新增 Case 及审核原文保存在被 Git 忽略的 `local_cases/`，不进入源码提交。Fictional Demo 仍不得计入业务 Case 数。

自动 Quality Gate 和 Claim Validation 只能证明结构、依赖、已实现的确定性事实规则及 Artifact 完整性通过，不能替代交底书和权利要求逐项材料支撑复核。新增 Run 反复证明：缩窄专利点、强化 Prompt 和增加小型确定性门禁可以拦截已知模式，但不能可靠消除新的语义强化或实现细节误写。

## 矩阵

| 输入 | 性质 | Run | 真实外部状态 | 自动结果 | 项目材料支撑复核 | 计入 3 Case |
|---|---|---|---|---|---|---|
| `c62283c1…` | 脱敏业务 Case，方法+系统 | `20260720102714-c62283c1` | Qwen passed；CNIPA `complete_with_records`，2 条可比较记录；无 Fixture/best-effort | Quality Gate passed；4 Claims；0 Issue；无 Claims 重建；11/11 Hash；DOCX 可打开 | PASS WITH REVIEW：上一 Run 的材料外“忽略标点、执行顺序、短路逻辑”已消失；两条从属项材料有据，但增量保护层次偏弱 | 是，`1/3` |
| `841ec752…` | Fictional Demo，方法+系统 | `20260720103316-841ec752` | Qwen/CNIPA passed；`complete_with_records`；无 Fixture/best-effort | Quality Gate passed；4 Claims；0 Issue | REWORK：Claims 出现材料未写明的“动态门限、加权耦合” | 否 |
| `841ec752…` | 同一 Fictional Demo 修复复验 | `20260720103817-841ec752` | Qwen/CNIPA passed；`complete_with_records`；无 Fixture/best-effort | 在 `basic_disclosure_content_check` 失败 | HARD FAIL：模型增加材料不存在的权重和 30/120 秒冷却时长；定量门禁正确阻断 | 否 |
| `841ec752…` | 同一 Fictional Demo 最终复验 | `20260720104439-841ec752` | Qwen/CNIPA passed；`complete_with_records`；无 Fixture/best-effort | Quality Gate passed；8 Claims；0 Issue；6 条从属复用 Warning；11/11 Hash；DOCX 可打开 | REWORK：无来源定量值已消失，但仍出现材料外“加权、实时、比值和预算定义”；Claim Plan Warning 明确承认“加权”不在 CASE MATERIALS | 否 |
| `9c6dd159…` | 脱敏业务 Case，Evidence 绑定与离线可靠性回放 | `20260720113832-9c6dd159` | Qwen/CNIPA passed；`complete_with_records`，3 条可比较记录；无 Fixture/best-effort | Quality Gate passed；4 Claims；0 Issue；11/11 Hash；DOCX CRC/打开通过；Claims 正文无内部 `TF-*` | REWORK：草案把实际“先校验再写出”写成“写入后校验”，并新增“低成本、防篡改、纯数据流、完全脱离运行时依赖”等无材料效果；前序 Run 还出现字符串归一化、唯一输入、不可变副本和内部 `TF-*` 泄漏 | 否；业务 Case 已覆盖，质量未通过 |
| `9c6dd159…` | 同输入修订复验 | `20260720122906-9c6dd159-rework` | 复用父 Run 真实证据；新 Qwen/CNIPA 调用 `0/0` | Quality Gate passed；4 Claims；0 Issue；13 项 Manifest Hash；DOCX CRC/打开通过；总耗时约 `1.002s` | PASS：Agent 预审与独立 GPT 均为 `4/4` feature PASS、0 阻断；项目所有者接受独立 GPT 结果为等效确认 | 是，`2/3` |
| `98cb63a9…` | 脱敏业务 Case，多模态清单校验与图像路径安全 | `20260720113313-98cb63a9` | Qwen/CNIPA passed；`complete_with_records`，1 条可比较记录；无 Fixture/best-effort | Quality Gate passed；4 Claims；0 Issue；11/11 Hash；DOCX CRC/打开通过；Claims 正文无内部 `TF-*` | REWORK：代码使用 `Path.is_absolute()` 和 `Path.parts`，草案误写为“以 `/` 开头”和任意 `..` 子串；并新增同步触发、原子失败和无中间状态。前序 Run 还捏造数据集名称、150+150 数量、线性内存和千级部署 | 否；业务 Case 已覆盖，质量未通过 |
| `98cb63a9…` | 同输入修订复验 | `20260720122906-98cb63a9-rework` | 复用父 Run 真实证据；新 Qwen/CNIPA 调用 `0/0` | Quality Gate passed；2 Claims；0 Issue；13 项 Manifest Hash；DOCX CRC/打开通过；总耗时约 `0.996s` | PASS：Agent 预审与独立 GPT 均为 `5/5` feature PASS、0 阻断；项目所有者接受独立 GPT 结果为等效确认 | 是，`3/3` |

独立 GPT 复核使用固定脱敏审核包，按预定义模板返回机器可读
`gpt_material_support_review_v1`：两个 Case Verdict 均为 `PASS`，整体 Verdict
为 `PASS`，`legal_opinion_provided=false`。归档原文 SHA-256 为
`17875f3685e113e47730265be2e5b276e67c5d755518174d65bdf067a1e52749`。
项目所有者明确接受该结果作为本项目材料支撑 Gate 的等效确认，因此计入项目级
`3/3 PASS`；审核主体仍记录为独立 GPT，不改写成人类或专利专业人员。

## 新增业务 Case 的关键失败证据

| Run | 自动终态 | 人工结论 | 证据用途 |
|---|---|---|---|
| `20260720110112-9c6dd159` | 自动通过 | REWORK：系统独立权利要求把 Claim Plan 内部 `TF-001/TF-003` 写入正文 | 形成 `no_internal_feature_id_in_text` 硬门禁 |
| `20260720110716-9c6dd159` | strict 在 Claim Validation 失败 | HARD FAIL：从属规划未完整覆盖；无 Fixture/best-effort | 证明新增内部标识门禁已生效且 strict 未放宽 |
| `20260720112548-9c6dd159` | 自动通过 | REWORK：字符串归一化、唯一输入、带时间戳/Hash 的不可变副本、中间态资产等无材料限定 | 证明缩窄到离线回放仍需人工语义核对 |
| `20260720110153-98cb63a9` | 自动通过 | REWORK：捏造 `ChineseWiki/CN-CC3M`、`150+150`，以及不依赖硬编码、线性内存、千级部署 | 形成裸数字和示例字面量硬门禁 |
| `20260720113313-98cb63a9` | 自动通过 | REWORK：绝对路径和 `..` 判断语义与真实代码不一致；新增原子性 | 证明最终源码级事实核对不能由当前自动 Gate 替代 |

## 已实施的最小修复

- Claim Plan 现在直接接收原始 `CASE MATERIALS`，不再只依赖差异分析和交底书等派生摘要。
- 交底书、Claim Plan 和 Claims Prompt 明确规定：派生摘要不能授权新增技术细节；示例参数只能原值、原标签使用；没有原始材料支撑的限定必须省略。
- Claim Validation 新增 `no_internal_feature_id_in_text`，阻断 `TF-001` 等 Claim Plan 内部标识进入最终权利要求正文。
- 定量事实检查覆盖材料外裸数字；结构化交底书阻断“例如/示例”语境下材料未提供的引号字面量。
- Claim Plan 和 Claims Prompt 禁止把材料中并列列出的动作自行强化为并行、并发、同步、原子、固定顺序、短路或“唯一权威”关系。
- 两个 REWORK Case 已通过 `revalidate` 形成独立修订 Run；父 Run、输入快照和真实检索证据保持不变，新外部调用为 `0/0`。
- 全量自动化为 `112/112`；未增加 Schema、模型修复轮次、外部依赖、服务、NLI 或质量平台；定量、真实性、依赖和安全硬门禁未放宽。

## 冻结边界

- 可以表述为“3 个业务 Case 的项目级稳定性 Gate 为 `3/3 PASS`”，但必须同时说明其中两个 Case 采用项目所有者接受的独立 GPT 等效确认；不得表述为“人类专利专业人员已审核”或“Prompt 已解决语义支撑”。
- Fictional Demo 只证明另一输入快照下的真实外部编排和失败语义，不证明真实业务稳定性。
- 两个新增业务 Case 已由 Agent 从现有项目中脱敏构造并完成真实验证；不再以“缺少 Case”为阻断。
- 当前发布质量门必须保留可追溯的材料支撑复核；自动 `strict`、Claim Validation 0 Issue 和 Artifact Hash 全通过均不能单独放行。项目所有者可明确接受独立复核结果，但必须记录审核主体、结论和 Hash。
- 本阶段停止继续完整重跑或无限叠加 Prompt。轻量 Claim–Evidence 人工审核包与
  `revalidate` 修订复验路径已经实施，两个 REWORK 草案也已完成最小修订；工具
  不自动判定语义支撑，项目级放行来自独立复核与所有者接受记录。专业专利语言和
  法律质量审核继续是独立边界。
