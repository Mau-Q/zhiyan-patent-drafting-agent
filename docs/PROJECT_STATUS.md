# 项目状态

> **文档职责**：这是当前开发状态的唯一权威入口。下方历史验证记录用于解释当前
> 结论，不替代 Git live 状态；分支、HEAD 与工作树必须通过本地 Git 命令确认。
> 冻结发布身份以 Git `v1.0.2` 标签和[变更记录](CHANGELOG.md)为准，阶段过程证据见
> [阶段结果](PHASE_RESULT.md)。完整导航见[文档与仓库导航](README.md)。

- **项目名称**：专利撰写 Agent
- **冻结版本**：`1.0.2`
- **当前阶段**：`BOUNDED_REPOSITORY_STRUCTURE_IMPROVEMENT`
- **当前状态**：`IMPLEMENTED_BOUNDED_REPOSITORY_STRUCTURE_IMPROVEMENT`
- **源码基准**：已合并的 `main` 能力；具体 checkout 以 live Git 状态为准
- **初始基线**：`7d26f2c5eab7fc5325fa44d30e991a3839f13621`
- **产品边界**：本地 Agent 工作流和 CLI；无前端、Web API、服务端、数据库、多用户或部署系统。
- **公开仓库**：[`Mau-Q/zhiyan-patent-drafting-agent`](https://github.com/Mau-Q/zhiyan-patent-drafting-agent)
- **正式 Release**：[`v1.0.2`](https://github.com/Mau-Q/zhiyan-patent-drafting-agent/releases/tag/v1.0.2)
- **完整设计说明**：[`PATENT_DRAFTING_AGENT_DESIGN.md`](PATENT_DRAFTING_AGENT_DESIGN.md)

## Owner Scope / Current Strategy

当前 owner 负责本地 Agent 工作流、技术材料输入合同、Run/Resume/输入快照、
Qwen/CNIPA Adapter、real/Fake/Fixture 分类、差异分析、DisclosureSections、Claim
Plan/Claims、确定性校验、证据与材料定位、修订/复验、Manifest/Artifact 身份，以及
独立 CLI 与 Agent 侧集成合同。

```text
OWNER_SCOPE_STATUS = DONE_WITH_HELD_UNKNOWN
OPEN_OWNER_ACTIONABLE = NONE
CURRENT_STRATEGY = DO_NOTHING
ACTIVE_FEATURE_DEVELOPMENT = STOPPED
CNIPA_GENERALIZATION = HOLD
```

`STOPPED` 表示当前没有证据支持主动开启功能扩展分支；它不禁止维护，也不禁止在
证据触发后修复可复现的 Agent-owned 缺陷。耐久路由原则是：

```text
PROJECT GAP != OWNER-ACTIONABLE ENGINEERING GAP
```

前端、后端产品平台、Web 产品化、Demo、UAT 组织、用户招募、竞赛交付物、专业专利
审核的组织工作和最终法律判断不属于当前 Patent Agent 工程任务。专业审核以后可以
暴露 Agent 缺陷，但组织该审核本身不是 Agent 缺陷。

以下分支是 `HOLD`、`DEFERRED` 或 `OUT_OF_SCOPE`，不是实施授权。当前 future-work
权威仍为[未来改进](FUTURE_IMPROVEMENTS.md#只保留未完成事项)，未完成路线项本身不足以
启动开发。

| Held/deferred branch | 当前状态 | 证据触发的 reopen 条件 |
| --- | --- | --- |
| CNIPA 更大泛化基准 / query planning | `HOLD` | 代表性真实撰写任务反复漏掉实质相关现有技术，且可归因于 Agent-owned 查询规划、去重、聚合或 Adapter 行为。 |
| IPC/CPC | `HOLD / NEEDS_PRODUCT_DECISION` | 已有具体分类字段假设、真实 Adapter 字段合同，并且预先定义了要改变的生产决策。 |
| 第二检索源 | `DEFERRED` | Human 改变检索架构，且证据表明单一来源实质阻碍已声明的辅助检索职责。 |
| 语义支撑 Judge/NLI | `HOLD` | 独立专业审核反复发现同一类无支撑特征/效果，且现有人审与修订路径无法充分控制。 |
| Prompt / reliability rules | `HOLD` | 当前版本中可复现地观察到具体错误类别。 |
| Word/WPS coverage | `HOLD / EXTERNAL_DEPENDENCY` | 目标平台实际复现实质内容或版式故障。 |
| Runner refactor / Claim workflow refactor | `HOLD` | 反复出现的耦合、状态或可测试性问题实质阻碍维护，且有保留 Run/Resume/历史行为的有界合同。 |
| 自动新颖性/创造性/FTO | `OUT_OF_SCOPE / DEFERRED` | 不能由路线项自动 reopen；需要 Human 明确改变产品与法律边界。 |
| 专业审核发现的问题 | 非自动 owner-actionable | 只有审核发现的具体、可重复 Agent-side 缺陷才进入 owner scope。 |
| 平台集成 | 非自动 owner-actionable | 真实集成暴露 Agent-owned 输入、输出、状态、身份、错误或 Artifact 缺陷。 |

`CNIPA_GENERALIZATION = HOLD` 的有界理由是：当前 3 主题/5 专利证据有限，但已支持
唯一有依据的查询规划改动；目前没有代表性真实任务证据表明 Agent 查询规划或
Adapter 行为反复造成实质性现有技术漏检，而更大基准现阶段不足以提供值得开启新
工程阶段的决策价值。

除此之外，只有满足已记录条件的实质新证据、可复现 Agent-core 失败、具体
Agent-owned 集成缺陷，或 Human 明确改变产品/owner scope，才能 reopen。

## 交付结论

V1.0.2 在 V1.0.1 基础上新增两种工作流模式：默认 `flow_first` 优先在安全边界内形成完整可审阅草案，`strict` 保留原失败关闭语义。best-effort 降级会写入 Run、Warning 和 Manifest；真实 CNIPA 全失败只保存真实失败并继续，不会静默替换为 Fixture。候选专利点新增事实约束，结构化交底书可对无材料依据的定量值执行一次可审计的确定性纠正，CNIPA 增加相关宽化词和页面导航瞬态重试。模式对比和后置优化见 [`WORKFLOW_MODES.md`](WORKFLOW_MODES.md)。

V1.0 冻结后的只读检查确认 5 项缺陷。V1.0.1 已修复 Delivery verifier 对禁止目录和 `.env.example` 密钥形态内容的漏检、Run ID 路径逃逸、Doctor Python 范围误判，以及 Fixture 零结果回退说明不准确；新增对应回归测试。当前源码树进一步实施了原生 Windows 兼容方案：跨平台 Python 安装/Demo 编排、PowerShell 薄入口、原生解释器识别、`npm.cmd`/Puppeteer/Playwright 探测、Windows 字体注册表检查和 UTF-8 子进程边界均已落地。

V1.0 已收敛安装、配置、运行、Resume、排错、安全和清理文档；具备根许可证、带 Hash 的 Python 锁文件、统一 Delivery verifier、Bootstrap 与一键 Fake Demo。Vendored Skill 的来源提交和 MIT License 完整保留，不需要安装后再次 clone。

当前 Python 合同为 `>=3.12,<3.15`，已在 Apple Silicon macOS 26.4 上实际验证 Python 3.12、3.13、3.14，并在 Windows 11 上验证原生 CPython 3.13.3。Windows Python 3.12/3.14 和 Linux 尚未完成当前源码树矩阵。Python 运行依赖通过 `requirements.lock` 固定精确版本与发行包 Hash；Node 通过现有 `package-lock.json` 和 `npm ci` 固定。Puppeteer 浏览器缓存固定到仓库内被忽略的本地缓存；Bootstrap 显式安装 Puppeteer Chrome，并使用 `python -m playwright install chromium` 安装 Playwright Chromium。

## 验证证据

### 2026-08-09 仓库结构与长期维护导航收口

- 新增 `docs/README.md`，集中路由当前状态、冻结发布、历史阶段、未来工作、架构、
  操作、运行模块、测试、脚本与基准；现有 verifier/发布证据引用路径均未迁移。
- 根 `AGENTS.md` 只保留耐久产品边界、按任务权威路由、vendor 与 Run/Resume/
  Manifest 保护、证据分类、安全、验证和 Git/发布约束，不再要求每个任务重读整个
  治理语料或在任意阶段强制提交。
- `PROJECT_STATUS.md` 是唯一当前状态入口；`PHASE_RESULT.md` 明确为追加式历史证据，
  `DEVELOPMENT_PLAN.md` 明确为阶段演进记录，`FUTURE_IMPROVEMENTS.md` 只以未完成事项
  表作为当前 backlog。
- 未移动文档、测试、脚本、benchmark 或 frozen evidence；未拆分 `runner.py`、
  `claim_workflow.py` 或测试文件，未修改产品运行、外部分类或 vendor 源码。
- `.playwright-cli/` 被确认为本地浏览器调试缓存，现由 Git 和交付测试源码复制器
  排除；现有页面快照与日志未删除。
- 本轮使用本地 Markdown/link/static 检查和 Repository verifier 验证；没有调用
  Qwen 或真实 CNIPA。详细 live Git 状态与最终测试结果以本轮交付报告为准。

### 2026-07-20 定向质量、效率与可用性收口

- 对 baseline 漏检的 3 件公开专利逐项复现。目标记录可由其标题/摘要核心字面词
  找回，确认根因是查询规划没有保留关键技术名词与动作，不是 Adapter 丢记录。
- 新增 `focused_core_terms` 种子策略，真实 CNIPA 5/5 查询完成，5 件已知相关专利
  全部进入 Top-3，Macro/Micro Recall@3 均为 `1.00`；真实报告 SHA-256 为
  `1298ddb1ac8a8e73f16f2d7bf9cbd8ec6de209bb61e780347469a2a78afab123`。
- 本轮真实外部耗时 `162.946s`。由于执行 5 条查询而 baseline 为 3 条，且外部响应
  条件发生波动，只确认召回改善，不宣称时间效率提升。
- 正式 Runner 仅收紧查询规划 Prompt：保留核心技术名词与操作、覆盖不同对象 +
  操作、避免近义重复；没有增加检索源、依赖、并发、数据库或平台。
- CLI 新增 `status --summary`；人工选择完成后的失败 Run 可不带 `--response`
  直接恢复。完整状态 JSON、首次选择合同、快照和 Hash 边界保持不变。
- Fixture 定向基准 5/5 查询完成、Macro/Micro Recall@3 均为 `1.00`；全量
  `135/135` 测试、compileall、Repository verifier 和 Fake 完整流程通过。本阶段
  没有调用 Qwen；真实报告和 Run 保持在 Git 忽略目录。

### 2026-07-20 Qwen 3.7 Plus API 配置升级（已进入 GitHub main）

- 被 Git 忽略的本地 `.env` 和公开配置示例已从旧版 `qwen-plus` 切换为
  `qwen3.7-plus`；API Key 未进入源码或验证输出。
- `qwen3.7-plus` 默认思考模式使首次完整 Run
  `20260720164724-c62283c1` 在候选生成阶段真实超时；Adapter 对严格 JSON 请求显式
  发送 `enable_thinking=false` 后，真实 smoke 和完整流程通过。
- 同代码、同输入 SHA-256、同 `strict` 合同完成当前 `qwen-plus` 基线
  `20260720170041-c62283c1` 与 3.7 Run `20260720165140-c62283c1`。两者均为真实
  Qwen/CNIPA、无 Fixture/best-effort、0 Claim Validation Issue，终态均为
  `completed_with_warnings`。
- 3.7 形成 12 项 Claims、5 个 Claim–Evidence feature；基线为 7 项、3 个。
  3.7 的 Warning/从属项为 `6/10`，基线为 `5/5`；结构化交底书正文约增加 21%，
  模型阶段耗时约增加 22%。
- 候选事实清洗问题 3.7 为 3 个、基线为 1 个，说明升级并非所有阶段都更稳定。
  两边 CNIPA 均全量零结果，不能评价召回、新颖性或创造性。完整证据见
  [`QWEN37_MODEL_COMPARISON.md`](QWEN37_MODEL_COMPARISON.md)。
- 项目所有者决定后续直接使用 `qwen3.7-plus`，不再增加跨 Case 模型泛化验证；
  单 Case 结论仍不外推为普遍质量结论。
- 3.7 Run 的 5 个 Claim–Evidence feature 经 owner-accepted GPT 逐项复核均为
  `SUPPORTED`，整体 `PASS`；独立审核记录 SHA-256 为
  `60b0301ffe1a7b992ba3763321d2fc61220a03cc7d05537103a3dd234c022e2e`，
  `legal_opinion_provided=false`，父 Run 未被改写。
- 同一 Run 的 DOCX 自动检查和 GPT 逐页复核均通过：3 页、空白页 0、页边溢出 0、
  中文字符保留 `1512/1512`，视觉复核 `3/3 PASS`。该结论只覆盖文档渲染和版式。

### 2026-07-20 DOCX 独立逐页视觉 QA（已进入 GitHub main）

- 新增 `qa-docx` CLI，在 Runner 外读取现有 DOCX，经 LibreOffice 生成 PDF、Poppler
  生成逐页 PNG；不调用 Qwen/CNIPA，不修改原 Run。
- 自动检查覆盖 DOCX CRC/打开、PDF/PNG 页数一致、空白页、页边溢出、中文文本
  保留率和最终 PDF 中文字体证据。未提供逐页复核时明确保持
  `visual_qa_status=manual_review_required`。
- 新增 `docx_visual_review_v1`：绑定 DOCX SHA-256，要求按顺序覆盖每一页并校验
  PASS/REWORK 一致性；审核主体区分 `gpt_visual` 与 `human_visual`，只确认版式，
  不冒充专利专业审核或法律意见。
- DOCX 导出在配置字体缺失时只选择本机已安装的 CJK 回退；新 Run Manifest 分开记录
  `configured_font`、`effective_font` 和 `font_fallback_used`。标题与后续正文保持
  同页，表格标题行重复且每个表格行禁止跨页拆分。
- 已真实复现旧渲染链中文变为方框；修复后 Fake `strict` Run
  `20260720162509-841ec752` 的脱敏 Fictional DOCX 生成 2 页清晰中文，字符保留
  `657/657`、空白页 `0`、页边溢出 `0`。GPT 实际检查 2/2 页并记录
  `visual_qa_status=passed`，Fixture 分类不变。
- 该结论只覆盖当前 macOS + LibreOffice/Poppler，不外推到 Word、WPS 或 Windows
  平台矩阵。完整合同见 [`DOCX_VISUAL_QA.md`](DOCX_VISUAL_QA.md)。
- 全量 `134/134` 测试、compileall、Repository verifier 和差异格式检查通过。

### 2026-07-20 CNIPA Recall@3 公开种子基准（开发分支）

- 新增 `benchmark-cnipa` CLI，Fixture 与真实 CNIPA 模式互斥；不需要 Qwen 配置，
  默认把报告写入被 Git 忽略的 `outputs/cnipa_benchmarks/`。
- 基准包含 3 个公开软件主题、5 件事先标注的相关中国发明公布，统计每条查询
  Top-3 去重并集的 Case、Macro 和 Micro Recall@3，不以返回数量替代召回率。
- Fixture baseline Macro/Micro Recall@3 为 `0.50/0.40`，扩展策略为 `1.00/1.00`；
  该结果只证明指标合同，记录来源明确为非实时 CNIPA。
- 真实 baseline 完整执行 3/3 查询，Macro/Micro Recall@3 为 `0.50/0.40`，
  外部耗时 `29.109s`。
- 真实同义词扩展完整执行 6/6 查询，Macro/Micro Recall@3 为 `0/0`，耗时
  `147.998s`；特征组合完整执行 6/6，召回与 baseline 持平，耗时 `67.434s`；
  上下位概念只完成 5/6，Micro Recall@3 下界为 `0.20`，耗时 `247.543s`。
- 没有扩展策略同时改善真实召回和时间效率，因此不修改正式 Runner。分类号辅助
  因当前 Adapter 无字段检索及 IPC/CPC 返回合同，记录为
  `not_evaluable_with_current_adapter`。
- 完整方法、报告 SHA-256 和限制见
  [`CNIPA_RECALL_BENCHMARK.md`](CNIPA_RECALL_BENCHMARK.md)。
- 全量 `127/127` 测试、compileall、Repository verifier、Fixture CLI、文档链接和
  差异格式检查通过；没有创建 Tag、GitHub Release 或 ZIP。

### 2026-07-20 章节材料定位与 Claims 专业质量门禁（开发分支完成）

- 新 Run 与修订 Run 均生成 `disclosure_evidence_review.json/.md`，覆盖技术问题、技术方案、有益效果和具体实施方式四个核心章节。
- 每个候选材料位置记录稳定段落 ID、源文件路径与 SHA-256、解析文本路径与行号、候选摘录和词面匹配分数；`automatic_support_decision=false`，不得解释为语义支撑结论。
- Claim–Evidence 候选位置同步补充稳定段落 ID；交底书与 Claims 两类定位 Artifact 均进入最终 Manifest 和 `prepare-revision` 工作区。
- `claim_validation_v2` 阻断正文显式起始编号与 `claim_number` 不一致、引用编号与 `depends_on` 不一致、正文保护主题与 `claim_type` 漂移、从属项没有清楚新增限定；正文未显式编号时由渲染器确定性补齐。含混用语、可能不清楚的在先基础和低词面对应只形成审核 Warning。
- Claims Prompt 同步要求引用编号、保护主题、术语和在先基础一致；专业质量状态不提供自动法律结论，也不替代专利专业人员审核。
- compileall、全量 `121/121` 测试和 Repository verifier 通过；Fake `flow_first` Run `20260720153318-841ec752`、Fake `strict` Run `20260720153327-841ec752` 与无外部调用修订 Run `20260720153335-841ec752-rework` 均通过。修订 Run 的新 Qwen/CNIPA 调用为 `0/0`，并成功生成包含两类定位 Artifact 的修订工作区。
- 新门禁进一步对既有 3 个真实业务草案执行零外部调用兼容性重放：Run `20260720153607-c62283c1-rework`、`20260720153607-9c6dd159-rework`、`20260720153607-98cb63a9-rework` 均为 Claim Validation v2 0 Issue、0 Warning、`professional_quality_status=passed`，未改写父 Run。

### 2026-07-20 审核闭环与修订效率（已合并 `main`）

- 新增 `prepare-revision`，从已完成 Run 生成被 Git 忽略的修订工作区，集中展示 Quality Gate、Claim Validation、Run Warning、Claim–Evidence 定位数量和可直接执行的 `revalidate` 命令。
- 工作区先校验父 Manifest，并记录父 Run state、输入、Claims 与所有复制文件 Hash；拒绝写到配置 `outputs_dir` 之外或覆盖已有目录。
- 新增 `record-review`，要求外部审核 JSON 与最终 Run 的输入/Claims Hash 一致、全部 feature 恰好覆盖、逐项结论与整体 PASS/REWORK 一致、`legal_opinion_provided=false`。
- 审核记录保存提交原文、规范化 JSON、Markdown 和文件 Manifest；审核主体区分 `owner_accepted_gpt`、`human_reviewer`、`patent_professional`，但身份均为提交者声明，Agent 不验证专业资质。
- 两个命令都不调用 Qwen/CNIPA、不修改父 Run；执行顺序、路径语义、材料外技术效果 REWORK、伪整体 PASS、法律意见标记和隐藏扩展字段均有离线回归。
- compileall、全量 `118/118` 测试和 Repository verifier 通过；Fake `flow_first` Run `20260720150700-841ec752` 与 Fake `strict` Run `20260720150701-841ec752` 均完成全部阶段，保持 `demo_completed_with_fixture` 分类且未发生真实外部调用。

### 2026-07-20 合并后收口

- V1.1.0 strict 质量与时间效率改进已合并到 GitHub `main`，本地 `main` 已同步到同一提交历史。
- 公开 Release 继续保持 `v1.0.2`；本次不创建新 Tag、GitHub Release 或 ZIP。
- 已完成的真实 strict 验收、3 Case 项目级 Gate、零外部调用修订复验和 112 项自动化证据保持不变。
- 后续优先级表只保留未完成事项；不再把已完成的单 Case 跑通、阻断修复、同 Case 复验和 3 Case 稳定性确认列为待办。

### 2026-07-20 质量与时间效率改进

- 新增 `revalidate` 修订复验命令：从已完成父 Run 创建独立修订 Run，父 Run 保持不变；只重新执行确定性内容检查、Claim Validation、Claim–Evidence 审核包和导出。
- 修订 Run 不调用 Qwen/CNIPA；只有输入快照 Hash 一致、父 Run CNIPA 三份证据内部一致、差异分析与交底书预览符合父 Manifest 时才允许复用，并在新 Manifest 记录父 Run、复用 Hash 和外部调用计数 `0/0`。
- 新 Run 生成 `claim_evidence_review.json/.md`，逐 feature 汇总 Claims、Claim Plan、差异特征、候选材料位置、解析文本行号和源文件 Hash。候选词面匹配不自动判定支撑，发布状态保持 `human_claim_evidence_review_required`。
- 新 Run 的 `stage_timings` 记录每个阶段的尝试、毫秒级开始/完成时间、耗时和结果；历史 Run 不迁移。
- compileall、全量 `112/112` 测试、Repository verifier 通过；Fake `strict` 完整 Run 和基于该 Run 的无外部调用修订复验均通过。
- 两个现有 `REWORK` 父 Run 已分别生成本地审核 Run `20260720121609-9c6dd159-rework` 和 `20260720121616-98cb63a9-rework`；二者外部调用均为 `0/0`，审核包各自定位到全部 4/5 个 feature，但未修改原草案、未完成人工支撑放行。
- 两个父 Run 的交底书、Claim Plan 和 Claims 已按原始材料做最小修订，并生成 `20260720122906-9c6dd159-rework`、`20260720122906-98cb63a9-rework`。二者 Quality Gate 和 Claim Validation 通过、0 Issue、13 项 Manifest Hash 一致、DOCX CRC/打开通过，外部调用仍为 `0/0`。
- 两个修订 Run 的阶段总耗时分别约 `1.002s`、`0.996s`；相较重新调用 Qwen/CNIPA，修订复验路径已证明具有直接时间收益。
- Agent 逐项材料对照预审覆盖 `4/4`、`5/5` feature，未再发现原 REWORK 中的材料外顺序、效果、路径判断或原子性限定。自动审核包仍按合同保持 `human_claim_evidence_review_required`。
- 独立 GPT 按固定审核包和响应模板完成第二视角复核：两个 Case Verdict 均为 `PASS`，9/9 feature PASS、阻断数 `0`、整体 Verdict `PASS`，并显式声明未提供法律意见。机器可读 JSON 已重新解析校验，原文 SHA-256 为 `17875f3685e113e47730265be2e5b276e67c5d755518174d65bdf067a1e52749`。
- 项目所有者明确接受独立 GPT 复核作为本项目材料支撑 Gate 的等效确认，因此项目级稳定性结论为 `3/3 PASS`。接受记录位于 Run 外部，不改写历史 Run；也不得表述为人类专利专业人员已审核或形成法律意见。
- 本阶段未调用新的真实 Qwen/CNIPA；3 Case 真实执行覆盖保持 `3/3`。

### 2026-07-20 strict 稳定性确认（完成）

- 同输入真实业务 Run `20260720102714-c62283c1`：真实 Qwen/CNIPA、`complete_with_records`、2 条可比较记录、无 Fixture/best-effort、4 Claims、0 Issue、11/11 Hash、DOCX 可打开。
- 人工材料支撑复核确认上一 Run 的“忽略标点、执行顺序、短路逻辑”已消失；当前两条从属项材料有据，但保护层次增量偏弱。
- Fictional Run `20260720103817-841ec752` 被无来源权重和 30/120 秒冷却时长正确阻断；未放宽 strict。
- Fictional 最终 Run `20260720104439-841ec752` 自动 Gate 通过，但人工复核仍发现材料外“加权、实时、比值和预算定义”，判定 `REWORK`；不得计入业务稳定性 PASS。
- Claim Plan 已直接接收原始材料；派生摘要不得授权新增技术细节。该 Prompt 改进降低风险，但没有证明可替代语义支撑复核。
- Agent 已从现有项目的已实现代码、合同和测试中脱敏整理另外两个本地 Case；Case 和选择响应均保持 Git 忽略。
- Evidence/可靠性回放 Case 最终 Run `20260720113832-9c6dd159` 与多模态路径安全 Case 最终 Run `20260720113313-98cb63a9` 均使用真实 Qwen/CNIPA、无 Fixture/best-effort，自动 Gate、Claims、11/11 Hash 和 DOCX 检查通过，但人工源码/材料支撑复核均判 `REWORK`。
- 新增门禁阻断最终 Claims 中的内部 `TF-*` 标识、材料外裸数字及未在材料出现的示例字面量；Prompt 禁止把并列操作强化为并行、同步、原子或唯一权威关系。
- 全量自动化为 `112/112`。3 个结构不同业务 Case 的执行覆盖为 `3/3`；两个原 REWORK Case 完成修订复验、Agent 预审和独立 GPT 复核后，由项目所有者接受为项目 Gate 等效确认，项目级稳定性结论为 `3/3 PASS`。完整矩阵见 [`STRICT_STABILITY_MATRIX.md`](STRICT_STABILITY_MATRIX.md)。

### 2026-07-20 strict 真实验收与门禁校准

- 历史同输入 Run 依次暴露 Claims 新增特征、Claim Plan 推荐类型、`depends_on` JSON 类型等内部合同阻断；这些证据用于区分真正质量问题与可无损格式差异。
- 门禁校准后，同输入真实 Run `20260720100907-c62283c1` 完整通过，最终 `completed_with_warnings`。
- Run 使用真实 Qwen、真实 vendored CNIPA、`workflow_mode=strict`、`best_effort.used=false`；Fixture 未使用。
- CNIPA 为 `complete_zero_results`，限制写入下游 Artifact，不构成完整查新或法律结论。
- 两个非空字符串数组经审计式规范化形成交底书文本；未执行缺字段恢复或 Claims 重建。
- 最终 4 项方法 Claims、Claim Validation 0 Issue；3 条从属高层 feature_id 复用 Warning 保留人工核对。
- Manifest 11 个 Artifact Hash 全部复算一致；DOCX CRC 和 `python-docx` 打开通过；自动视觉 QA 未执行。
- compileall、110/110 项测试、Repository verifier 通过；Fake `flow_first` 和 Fake `strict` 完整路径通过。

### V1.0.2 当前发布证据

- Windows 11 + 原生 CPython 3.13.3（`win-amd64`）：PowerShell Bootstrap 完整重放通过；锁定 Python 依赖、项目、`npm ci`、Puppeteer Chrome、Playwright Chromium 和 `pip check` 全部通过。
- Windows 全量回归：compileall 与 106/106 项测试通过；普通用户无 symlink 权限和 GBK/UTF-8 子进程边界已有回归。
- Windows `doctor --fake`：整体 `passed`；Python、Node、npm、`mmdc.cmd`、Puppeteer Chrome、文档导出工具和 Playwright Chromium 均通过。
- Windows Mermaid smoke：vendored `mermaid_render.py` 实际启动 `mmdc.cmd` 与项目本地 Puppeteer Chrome，生成中文 PNG。
- Windows 最终 Fake Run：`20260719105432-841ec752`；状态码 `10` 人工中断后跨进程 Resume，最终 `demo_completed_with_fixture`。
- Windows Artifact：6 项 Claims、Claim Validation 0 Issue、Markdown、DOCX 与必需 SHA-256 完整；DOCX SHA-256 `7c74c0f6e6a73c3c71377ab3bf9af846cb17398ca549a3c1a6ca5a0e4d611c66`。
- Repository verifier 通过；安装态工作区因包含 `.venv`、`runs`、`node_modules` 等本地产物会按设计被 Delivery verifier 拒绝，新增回归确认同一源码的干净交付副本通过。
- Windows 真实端到端 Run：`20260719115206-841ec752`；真实 `qwen-plus`、真实 vendored CNIPA、无 Fixture，最终 `completed_with_warnings`。
- 真实 CNIPA 聚合 `partial_with_records`：3 条查询成功、2 条零结果、1 条工具错误，去重后 7 条可比较记录；限制已写入全部下游 Artifact。
- 真实 Quality Gate 通过；一次确定性移除无依据定量值，一次按 Claim Plan 重建 Claims；最终 5 项 Claims、Claim Validation 0 Issue。
- 真实 Artifact Manifest Hash 全部复算一致；DOCX CRC 和 `python-docx` 打开检查通过；API Key 精确泄漏匹配为 0。
- 完整脱敏证据见 [`REAL_EXTERNAL_VALIDATION.md`](REAL_EXTERNAL_VALIDATION.md)。

### V1.0.2 发布前 `flow_first` 阶段历史证据

- `flow_first` 模式开发阶段的历史快照（V1.0.2 发布前）使用 Python 3.14.6：compileall、91/91 测试、repository verifier、Delivery verifier、`doctor --fake` 全部通过。
- 默认 `flow_first` Fake Run：`20260719095656-841ec752`；状态码 `10` 中断后跨进程 Resume，最终 `demo_completed_with_fixture`，6 项 Claims、Claim Validation 0 Issue、DOCX 成功。
- 显式 `strict` Fake Run：`20260719095706-841ec752`；同样完成全部阶段，证明严格模式保留原有正常路径。
- 故障注入覆盖：真实 CNIPA 全失败但不使用 Fixture 的 `flow_first` 完成路径、全部模型阶段不可用的完整 best-effort 路径、Claims 模型失败的确定性最小草案、交底书单次恢复仍不完整的最小结构化补齐。
- 本阶段未调用新的真实 Qwen 或真实 CNIPA；历史真实证据保持不变。

## 后续改进冻结决议

- V1.0.2 保持当前公开交付基线，不继续修改运行语义或自动启动新 Pilot。
- 3 个结构不同的真实 `strict` 业务 Case 已完成执行覆盖和项目级材料支撑 Gate，结论为 `3/3 PASS`；其中 2 个由项目所有者明确接受独立 GPT 复核作为等效确认。
- 自动 Claim Validation 0 Issue 不等于材料支撑通过；两个新增业务 Case 已再次证明该边界。
- 当前流程必须保留可追溯的交底书/Claims—材料逐项复核；自动完成状态本身不能放行。项目所有者可以明确接受独立复核结果作为项目 Gate，但必须记录审核主体和证据 Hash。
- 轻量 Claim–Evidence 审核包和无外部调用的修订复验路径已实施；自动语义支撑裁决仍未实施。实际专利申请前的人类专业审核继续作为独立边界。
- 当前未完成优先级、验收矩阵和安全边界见 [`FUTURE_IMPROVEMENTS.md`](FUTURE_IMPROVEMENTS.md#当前后续优先级)。

### V1.0.1 历史交付证据

- V1.0.1 环境 Python 3.14.6：compileall、84/84 测试、repository verifier、Delivery verifier、`doctor --fake` 全部通过。
- 交付归档测试覆盖 UTF-8 中文文件名、文件内容、可执行位、CRC 和父路径拒绝。
- 新增回归确认源码包中的 `runs/` 等禁止目录会失败、`.env.example` 密钥形态值会失败、Run ID 不能越出 `runs/`、Doctor 只接受 Python 3.12/3.13/3.14。
- 修复后 Fake Run：`20260717165038-841ec752`；先以状态码 `10` 到达人工选择，再跨进程 Resume，最终为 `demo_completed_with_fixture`。
- Python 3.12 干净虚拟环境：锁定安装、项目安装、compileall、77/77 测试通过。
- Python 3.13 干净交付目录：锁定安装、`npm ci`、Playwright Chromium、Delivery verifier、77/77 测试通过。
- 干净环境 Fake Run：`20260717162404-841ec752`；先以状态码 `10` 到达人工选择，再跨进程 Resume。
- Fake 最终状态：`demo_completed_with_fixture`；Fixture 明确标记为非真实 CNIPA。
- Fake Artifact：结构化交底书完整；程序生成 Markdown；DOCX 成功；2 项独立规划；6 项方法/系统 Claims；Claim Validation 通过且 0 Issue；所需 SHA-256 完整。
- 真实 Qwen smoke：`qwen-plus` 结构化返回 `status=ok`。
- 真实 CNIPA smoke：查询“专利文书生成”，状态 `zero_results`，0 条记录，诚实视为外部查询成功，不升级为查新结论。

## 错误场景证据

当前自动化测试覆盖真实模式缺配置、Qwen 认证失败、Qwen 非法 JSON、候选事实约束、空材料、无效专利点选择、原 Case 删除后 Resume、CNIPA 全部零结果、部分超时、页面导航重试、全部故障、Fixture 未授权、结构化交底书缺字段与一次定量值纠正、可审计字符串数组规范化、Claim Plan 推荐类型规范化、Claims 依赖格式与关系错误、从属高层 feature_id 复用 Warning、DOCX 必需/可选失败语义，以及交付门禁、源码树归档、Python 范围、Run 路径、Windows 虚拟环境布局、PowerShell/UTF-8、`mmdc.cmd` 和浏览器探测回归。

## 安全与交付边界

- `.env`、API Key、`.venv/`、`node_modules/`、`runs/`、`local_cases/`、`outputs/`、日志、缓存、真实材料和真实生成文书不得进入归档。
- Delivery verifier 检查必需文件、许可证、上游提交、绝对路径、明显密钥、依赖锁、核心导入、CLI、DisclosureSections、Claim Validation 和第三方声明。
- 有 Git 元数据时，归档通过 `scripts/build_delivery.py` 从最终干净 commit 生成；正式源码包缺少 `.git` 时，脚本使用明确禁止项过滤源码树。两种路径都在临时目录解压并运行 Delivery verifier；`dist/` 保持忽略。
- V1.0.2 已发布到公开 GitHub 仓库；质量改进源码已合并 `main`，但未创建新 Tag 或 Release。后续标签、Release 或新 Pilot 必须经过明确授权。

## 已知限制

- CNIPA 可能零结果、部分超时、WAF/验证或全部故障；无可比较记录时不形成正式查新结论。
- 交底书与权利要求是 AI 辅助草案，必须由专利专业人员审核。
- DOCX 独立逐页 QA 已实现，但只证明被检查的 LibreOffice/Poppler 组合，不保证
  Microsoft Word、WPS 或跨平台视觉一致性。
- 原生 Windows 当前仅完成 CPython 3.13 实机验收；3.12/3.14、字体回退及
  Office/WPS 显示矩阵尚未完成。
- `npm ci` 当前报告 8 个不阻断运行的上游依赖告警（6 moderate、2 high）；冻结阶段未执行不安全的自动升级或 `npm audit fix`。
- OCR、复杂版面、第二检索源、支撑矩阵、NLI、充分公开判断、授权概率、法律意见、审查意见答复、FTO、多法域、前端/Web API、部署、数据库、多用户、RAG 和多 Agent 均不在 V1.0。
