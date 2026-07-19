# PATENT_DRAFTING_AGENT_INDEPENDENT_BASELINE_V0_1 验收检查

## 来源与结论

- 来源：阶段 1 只读 Checker，由用户在 `PATENT_DRAFTING_AGENT_BASELINE_RELIABILITY_REWORK_V0_1_1` 返工任务中提供。
- Verdict：`REWORK`
- BLOCKER：`0`
- MAJOR：`6`
- MINOR：`2`
- 本报告保存 Checker 原结论，不代表问题已经关闭；每项关闭状态以本次返工的实现、测试和阶段结果为准。

## 原始问题

### PA-MAJ-001：自检失败仍标记完成

`self_check.json` 为 `passed: false` 时，运行仍可进入 `completed`；修订后没有第二次自检，自检失败也不会阻断最终状态。

### PA-MAJ-002：无来源定量数据被写成“实测”事实

输入材料未提供依据时，模型仍生成吞吐量、百分比、提升/下降比例、P/E cycle 等实验结果，并使用“实测”“测试表明”等确定性措辞。

### PA-MAJ-003：CNIPA 零结果与真实故障混淆

零结果被统一抛为 `SearchError`，与网络错误、超时、WAF、工具错误和解析错误混在一起；Fixture 回退原因与正式完成语义也未充分区分。

### PA-MAJ-004：DOCX 生成成功与视觉通过未分离

只要 DOCX 文件存在就标记通过；字体缺失、渲染检查和人工视觉验收未分别记录。

### PA-MAJ-005：空解析结果可以继续生成

Runner 只检查是否存在解析结果项，不检查有效文本长度；全部为空或有效内容不足时仍可能调用模型并继续生成。

### PA-MAJ-006：核心错误路径缺少测试

Qwen、CNIPA 和 Runner 的超时、网络、重试、零结果、Fixture 授权、质量 Gate、空材料、DOCX 失败、恢复与输入 Hash 等关键路径缺少自动化回归测试。

### PA-MIN-001：CNIPA smoke 不应依赖 Qwen 配置

`smoke-cnipa` 不应加载或要求 Qwen 配置；`doctor --skip-qwen --live-cnipa` 应将 Qwen 检查标为 `skipped`，且不因明确跳过 Qwen 而失败。

### PA-MIN-002：Resume 不应依赖原始 Case 路径

恢复过程重新读取原始 `source_case`；原始 Case 被移动、删除或修改后，Run 无法仅依赖自己的输入快照恢复。

## 返工关闭记录

在后续 `PATENT_DRAFTTING_AGENT_BASELINE_SCOPE_CONSOLIDATION_V0_1_2` 中，阶段目标被收口为独立流程基线。以下关闭状态按该范围判定，原始严重级别保持不变：

- `PA-MAJ-001`：已关闭。基础阻断项失败不能进入成功状态；综合 Skill 的一般优化建议改为 Warning。已有两轮结构仅用于一次修订和一次基础阻断确认，不增加轮次。
- `PA-MAJ-002`：已关闭。结构化定量检查拦截无来源的已实测数字，一次修订后仍有明显问题则失败。
- `PA-MAJ-003`：已关闭。CNIPA 零结果与六类故障结构化区分；Fixture 显式授权并标记原因；Fixture Run 不使用正式完成状态。
- `PA-MAJ-004`：已关闭。DOCX 生成、字体、渲染检查和视觉 QA 分开记录；未执行视觉检查为 `not_run`。
- `PA-MAJ-005`：已关闭。逐文件记录解析状态和有效字符数，总内容不足时在模型调用前停止。
- `PA-MAJ-006`：已关闭。Qwen、CNIPA 和 Runner 核心错误/恢复路径已有离线自动化回归测试。
- `PA-MIN-001`：已关闭。`smoke-cnipa` 不要求 Qwen；`doctor --skip-qwen` 将 Qwen 检查标为 `skipped`。
- `PA-MIN-002`：已关闭。`resume` 使用 Run 内带 Hash 的输入快照；删除原始 Case 后仍可恢复。

详细验证和 Demo 证据见 `docs/PHASE_RESULT.md`。
