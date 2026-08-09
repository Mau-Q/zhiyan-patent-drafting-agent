# 未来改进

> **文档职责**：当前待办只以[“只保留未完成事项”](#只保留未完成事项)表为准。
> “已完成实施顺序”和各版本边界保留为历史/约束参考，不表示仍需执行，也不构成
> 外部调用、架构扩展、发布或下一阶段授权。当前项目结论见
> [项目状态](PROJECT_STATUS.md)。

## flow_first / best-effort

默认 `flow_first` 的实现边界、与 `strict` 的对比以及字段支撑、降级等级、受限修复轮次、Claim 类型/层级、Claim–Evidence、差异覆盖、真实案例统计、DOCX 跨平台一致性和阶段级策略配置等待优化项，统一维护在 [`WORKFLOW_MODES.md`](WORKFLOW_MODES.md)。这些优化不得弱化真实与 Fixture 的证据边界。

## 当前后续优先级

V1.0.2 已完成默认 `flow_first` 的真实 Qwen + CNIPA 端到端验收；真实 Run `20260719115206-841ec752` 最终为 `completed_with_warnings`，期间发生一次无依据定量值的确定性纠正和一次 Claims 确定性重建。2026-07-20 完成质量门禁校准后，同输入真实 `strict` Run `20260720100907-c62283c1` 已完整通过。随后 3 个结构不同业务 Case 完成执行覆盖，两个 REWORK Case 经最小修订、零外部调用复验、Agent 预审和独立 GPT 复核通过，并由项目所有者接受为项目 Gate 等效确认；当前项目级稳定性结论为 `3/3 PASS`。独立 DOCX 自动逐页检查和 GPT/人工复核合同已实现；实际申请前的专利专业审核继续作为独立边界。

公开发布的 V1.0.2 继续作为交付基线；权利要求质量、CNIPA 初始召回基准、DOCX 视觉 QA 和本轮定向质量改进均已进入 GitHub `main`。本轮不创建新 Tag、GitHub Release 或 ZIP。后续优化不得放宽 `strict` 的失败关闭语义，也不得把自动 Gate 或 GPT 复核表述为专利专业审核或法律结论。

### 只保留未完成事项

完整流程、真实 strict 验收、最小阻断修复、同 Case 复验、3 Case 项目级稳定性确认、轻量 Claim–Evidence 审核包、零外部调用 `revalidate`、修订工作区和独立审核记录均已完成。已复现的执行顺序与路径语义 REWORK 也已进入离线审核合同回归；后续表格不重复列出这些已完成项。

| 排名 | 级别 | 改进项 | 完成标准 |
|---:|---|---|---|
| 1 | P0 | 保持完整流程可回归 | 135 项测试、compileall、Repository verifier、Fake `flow_first` 和 Fake `strict` 继续通过；任何后续变更不得破坏真实/Fixture、快照、Hash 和法律边界 |
| 2 | P1 | 扩展 CNIPA 召回基准与字段检索能力 | 当前 3 主题/5 专利种子集的核心字面词策略真实 Recall@3 已达 `1.00`，但样本太小；增加独立专业标注和更多领域，在 Adapter 具备可验证 IPC/CPC 字段入口后再评估分类号辅助 |
| 3 | P2 | 新颖性/创造性结构化辅助分析 | 在召回基准通过后输出最接近现有技术、区别特征、技术效果、客观技术问题、组合启示和反向证据；只辅助人工，不自动给出法律结论 |
| 4 | P2 | 补齐平台矩阵 | Windows Python 3.12/3.14、字体与 Office/WPS 组合完成实机验证后，才能扩大 Windows 支持声明 |

### 已完成实施顺序

1. **F0：基线复验**。不新增 Harness，只重跑已有测试、verifier 和两个 Fake 完整流程。
2. **F1：单个真实 strict Run**。已完成；失败证据与最终成功证据见 `PROJECT_STATUS.md` 和 `PHASE_RESULT.md`。
3. **F2：最小阻断修复**。已完成质量门禁校准和对应离线回归，没有放宽真实性、支撑、依赖和安全硬边界。
4. **F3：同 Case 复验**。已恢复同输入同 Run 完成全部阶段；`input_snapshot.sha256` 与历史 Run 一致，未通过换输入或 Fixture 制造成功。
5. **F4：小规模稳定性确认**。真实执行覆盖和项目级材料支撑 Gate 均完成 `3/3`；两个修订 Case 的独立 GPT 结果由项目所有者接受为等效确认。Fictional 外部 smoke 不计入。证据见 [`STRICT_STABILITY_MATRIX.md`](STRICT_STABILITY_MATRIX.md)。
6. **F5：质量与时间效率专项**。已实施轻量 Claim–Evidence 审核包、阶段计时和不调用外部服务的 `revalidate` 修订路径；两个 REWORK Case 的最小修订复验均在约 1 秒完成，Quality Gate、Claim Validation、Manifest Hash 和 DOCX 检查通过，新外部调用为 `0/0`。自动语义裁决和更大规模专业检索基准继续后置。
7. **F6：审核闭环与修订工作区**。已新增 `prepare-revision` 和 `record-review`，集中输出问题与修订入口，并将外部审核主体、逐 feature 结论及 Run/Claims/审核文件 Hash 保存为不改写父 Run 的独立记录。已复现的顺序、路径语义和材料外技术效果错误被固定为 `REWORK` Fixture，含非支撑 feature 的伪整体 `PASS` 会失败关闭。
8. **F7：章节材料定位与 Claims 专业质量门禁**。四个核心交底书章节新增候选材料段落、稳定段落 ID、解析行号和源文件 Hash；`claim_validation_v2` 阻断显式正文编号、引用编号或保护主题与元数据不一致及无新增限定的从属项，并把含混用语、在先基础与低词面对应保持为人工复核 Warning。正文未重复编号时由渲染器确定性补齐。两类检查均不自动给出材料支撑或法律结论。
9. **F8：CNIPA Recall@3 公开种子基准**。新增 3 个公开主题、5 件已知相关专利、
   Fixture/真实双模式和 Macro/Micro Recall@3。真实 baseline 为 `0.50/0.40`；
   定向核心字面词策略为 `1.00/1.00`，因此只把“保留核心技术名词与操作”的最小
   规则写入查询 Prompt；不同条件下 `162.946s` 的外部耗时不支持效率提升结论。
   分类号辅助因当前 Adapter 无字段合同而明确保持不可测。证据见
   [`CNIPA_RECALL_BENCHMARK.md`](CNIPA_RECALL_BENCHMARK.md)。
10. **F9：DOCX 独立逐页 QA**。新增 `qa-docx`，不进入 Runner、不调用外部模型或
    检索服务；分开记录渲染、自动版式和 GPT/人工逐页复核状态。新导出记录配置字体、
    实际字体与回退，标题与后续段落保持同页，表格行禁止跨页拆分。脱敏 Fictional
    DOCX 的 2 页真实渲染、657/657 中文字符和 GPT 逐页复核通过。
11. **F10：运行摘要与恢复简化**。新增 `status --summary` 汇总下一动作、总耗时、
    最慢阶段、降级/阻断、审核状态和关键 Artifact；首次人工选择后，后续失败恢复
    不再要求重复传入选择响应。完整状态合同和首次选择校验保持不变。

当前阶段只记录以下最小指标：Run 是否完整、停止阶段、是否使用修复/降级、外部调用状态、Claim Validation Issue 数、Artifact/Hash 是否完整、DOCX 是否可打开以及人工修改量。样本较少时只报告事实，不建立综合质量分数，也不转换为新颖性、创造性、授权概率或其它法律评分。

当前 Fictional smoke 已复现“自动 Gate 通过但材料支撑复核不通过”。因此，自动 0 Issue 不能单独计为稳定性 PASS；新增业务 Case 必须同时记录逐项材料支撑结论、审核主体和证据 Hash。当前轻量 Claim–Evidence 合同只提供候选定位、解析文本行号和 Hash，不自动作出支撑结论，也不继续只靠 Prompt 叠加规则。

单个 `strict` 真实验收 Run 必须同时满足：

- `workflow_mode = strict`
- `best_effort.used = false`
- 未授权且未使用 Fixture
- 真实 Qwen 和真实 CNIPA 调用证据完整，外部失败与检索限制如实持久化
- Quality Gate 通过
- Claim Validation 为 0 Issue，且未经过确定性 Claims 重建
- 必需 Artifact 和 Manifest Hash 全部有效
- DOCX 可生成、可打开；视觉 QA 结果单独记录
- `.env`、API Key、完整敏感材料、模型请求/响应和生成文书不进入 Git 或公开交付包

`flow_first` 仍需作为回归基线保留，确保 strict 优化不会破坏日常试跑、人工中断/Resume、可审计 best-effort 和 Fixture 证据边界。公开 V1.0.2 Release 内容保持不变；`main` 已具备项目级 strict 稳定性结论，但不自动启动新的真实外部调用。

## V1.0 独立交付冻结边界

- V1.0 独立交付阶段的历史冻结状态为 `INDEPENDENT_DELIVERY_CANDIDATE_FROZEN`；当前公开基线已是 V1.0.2，仍不自动继续质量优化或新 Pilot。
- CNIPA 召回、超时、WAF/验证和第二检索源继续后置；零结果和部分失败不得升级为现有技术不存在或正式查新结论。
- 交底书、Claim Plan 和 Claims 继续要求专利专业人员审核，不提供最终文书质量保证。
- DOCX 跨平台视觉一致性、字体自动安装和 Claims DOCX 继续后置；当前独立逐页 QA
  只证明被检查的 LibreOffice/Poppler 渲染组合。
- `npm ci` 当前 8 个上游依赖告警（6 moderate、2 high）记录为非阻断已知问题；不得在冻结阶段运行 `npm audit fix` 或擅自升级 vendor。

在 `PATENT_DRAFTING_AGENT_STRUCTURED_DISCLOSURE_OUTPUT_V0_3_5` 之后，以下事项明确后置：

- 在不影响历史 Run `status` 和已有 Artifact 查看时删除剩余无调用方的 Legacy Markdown 标题识别、围栏规范化、章节插入和模型全文自检代码；不得重新启用为新 Run 降级路径；
- 专业代理人层面的说明书和权利要求语言审校、术语统一、参数边界、实施例丰富度与技术效果严谨性优化；
- 独立交付包的内容、安装、运行、脱敏、Hash 和验收清单验证；
- 在后续明确授权的阶段评估是否需要独立图示结构；不得恢复模型内嵌 Mermaid 或建设围栏修复器；
- 更宽泛的检索词质量评估和检索召回优化；不得通过反复真实查询改写本次冻结 Pilot；
- CNIPA 外部超时与稳定性改进；该历史阶段没有加入自动重试，当前 V1.0.2 只对页面导航导致的 Execution Context 瞬态错误重试一次，仍不加入第二检索源或 Fixture 兜底；
- Claim Element–Evidence 的自动语义支撑裁决；当前只具备人工审核包；
- 先行基础、术语一致性、充分公开和保护范围的深层语义判断；
- 多套宽窄保护方案、多轮权利要求优化和专利代理人最终交付质量；
- 权利要求 DOCX 单独导出和视觉 QA；
- 新颖性、创造性、授权概率、侵权、FTO 或其它自动法律意见；
- 用户现有本地解析服务接入；
- 更强的 PDF、复杂表格、图片、图表、SmartArt 和 OCR；
- RAG、向量检索、Hybrid Search、语义重排、Judge/NLI 和多模型路由；
- Web API 或 FastAPI、前端、企业部署、队列、数据库、多用户权限和多租户；
- 多 Agent 协商；
- 审查意见答复和多法域工作流。

## V0.3.5 结构化交底书边界

- 新 Run 只执行 `DisclosureSections JSON → Pydantic → optional one recovery → deterministic Markdown → one basic check`，不维护第二套可执行 Markdown 生成路径。
- `disclosure_sections.json` 是交底书主业务资产；Markdown/DOCX 是派生输出。历史 Run 不迁移、不重写、不继续 Resume。
- 唯一真实 Run `20260717155836-c62283c1` 已完成结构化交底书、4 项方法/系统 Claims、Claim Validation、Markdown、DOCX 和 Hash；最终 `completed_with_warnings`。
- 真实 CNIPA 7 条为 5 条 `zero_results`、2 条 `tool_error`、0 命中，聚合 `partial_no_records`；Fixture 未使用。不得将该证据升级为完整查新或现有技术不存在结论。
- Pilot Verdict 为 `PILOT_PASS_WITH_ISSUES`，已具备进入独立交付包验收条件；本阶段不继续增加格式恢复、文书重写或质量 Gate。

## V0.2 当前质量边界

- 差异分析只基于当前返回的 CNIPA/Fixture 记录逐项比较；`zero_results` 不支持“现有技术不存在”等否定性结论。
- Fixture 分析只用于演示 Agent 流程，不构成真实现有技术检索结论。
- Claim Plan 和 Claims 是 AI 辅助草案，当前确定性检查不等于专业法律审查。
- 当前检查覆盖编号、依赖、循环、在先编号、新增特征、规划覆盖、公开号/链接、法律结论和无来源定量事实；不覆盖完整支撑矩阵或深层语义充分公开。
- 交底书 DOCX 生成、字体可用性、渲染检查和人工视觉 QA 继续分开记录。

## V0.3 Pilot 观察边界

- 真实 CNIPA 全 `zero_results` 已不再因 Runner 工程缺陷阻断；零结果只形成 Warning。
- 本次差异分析没有公开号或 comparison，但候选区别特征理由仍错误暗示未披露；该质量约束尚未实现。
- 本次交底书未通过现有语义 Markdown 合同，因此不能评价交底书、Claim Plan、Claims 或导出质量。
- 继续开发、真实 Pilot 重跑或 Prompt 调整均需要新的明确授权。

## V0.3.1 修复与复跑边界

- 零可比较记录限制模式和交底书语义章节合同已由 40 项自动化测试覆盖，不再列为代码待修项。
- 唯一一次真实复跑 Run `20260717143158-c62283c1` 在 `search_prior_art` 因真实 CNIPA 混合 `zero_results`/`timeout` 状态停止，未使用 Fixture。
- 新 Run 未到达差异分析、交底书、Claim Plan、Claims、Validation 或 Export，因此两个修复仍缺真实端到端确认。
- 不把 CNIPA timeout 扩展为检索召回优化、自动重试、第二检索源或 Fixture 成功；后续任何真实重跑均需新授权。

## V0.3.2 部分检索恢复边界

- 查询级证据已逐条持久化，Resume 去重和五态聚合由 45 项离线测试覆盖。
- 唯一真实 Run `20260717145207-c62283c1` 的 7 条查询为 5 条 `zero_results`、2 条 `timeout`、0 命中；聚合 `partial_no_records`，未使用 Fixture。
- 检索阶段不再阻断：差异分析完成 4 个目标特征、0 个 comparison、0 个候选区别特征和 4 个 Claim drafting candidates；交底书预览完成。
- 交底书生成因缺少 3 个必需语义章节停止，后续 Claim Plan、Claims、Validation 和 Export 未运行；Pilot 仍为 `PILOT_BLOCKED`。
- 当前不具备独立交付包冻结条件；检索召回、CNIPA 稳定性和文书输出稳定性均保持后置。

## V0.3.3 缺失章节补全边界

- 单次定向补全、严格字段合同、确定性合并、已有章节保护、二次语义校验、结构化失败和 Resume 去重由 62 项测试覆盖。
- 显式 Fake 缺章流程补全 1 次后完成 6 项 Claims、Validation 和 Export；Fixture 状态明确，不代表真实外部成功。
- 唯一真实确认复用 Run `20260717145207-c62283c1`；未重复 CNIPA、差异分析或查询，未使用 Fixture。
- 真实 Qwen 返回三个请求字段，但旧原稿仅有 1 个 Markdown 围栏标记且未闭合；确定性合并后只恢复 `TECHNICAL_FIELD`，仍缺 `BENEFICIAL_EFFECTS`、`EMBODIMENTS`。
- 未自动闭合围栏、未重写已有技术方案、未进行第二次补全、未创建新 Run。Pilot 保持 `PILOT_BLOCKED`，不具备独立交付包冻结条件。

## V0.3.4 Markdown 结构规范化边界

- 只处理首个非空行上的唯一未闭合整篇 Markdown 外层包装；不在末尾补闭合标记，不处理正文中部、嵌套、交错或代码语言不明确的围栏。
- 原始与规范化 Artifact 分开保存并记录 SHA-256；补全合并后复用同一检查，不增加补全轮次或整篇重生成。
- 74 项离线测试和 Fake 完整流程通过；Fake 只补全一次并完成 6 项 Claims、Validation 与 Export，不能代表真实外部成功。
- 真实 Run `20260717145207-c62283c1` 只恢复一次；原围栏为第 72 行正文中部 `mermaid`，按 `ambiguous_markdown_fence` 停止。未调用 Qwen、未重复 CNIPA 或差异分析、未使用 Fixture，原始与上游 Hash 不变。
- 完整结构化 Section Schema、正文中部代码围栏的窄合同、检索召回和专业文书质量仍保持后置；Pilot 为 `PILOT_BLOCKED`，不具备独立交付包验收条件。
