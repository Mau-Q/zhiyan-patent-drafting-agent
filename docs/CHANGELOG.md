# 变更记录

## Unreleased

- 新增 `docs/README.md` 作为文档、运行模块、测试、脚本、基准和历史证据的统一导航；
  明确 `PROJECT_STATUS.md`、`PHASE_RESULT.md`、`DEVELOPMENT_PLAN.md` 与
  `FUTURE_IMPROVEMENTS.md` 的权威和生命周期边界，不迁移既有冻结/引用路径。
- 将根 `AGENTS.md` 收敛为耐久产品合同、按任务权威路由、vendor 与 Run/Resume/
  Manifest 保护、证据分级、外部调用和 Git/发布边界；移除每次任务全量重读治理文档
  及每个任意阶段强制提交的工作流微管理。
- 忽略本地 `.playwright-cli/` 页面快照与控制台日志，并在交付验证测试复制源码树时
  排除该工具缓存，避免本地浏览器调试产物污染 clean-package 验证；不删除现有缓存。
- 重构 README 信息架构：首页改为按“能力边界 → 最快体验 → 真实 Case → 人工选择与
  Resume → 输出与修订”组织，详细阶段证据下沉到项目状态文档；命令、模式、
  Fake/Fixture 和法律边界保持与当前 CLI 一致。
- 对真实 baseline 的 3 件漏检逐项归因：Adapter 未丢记录，根因是查询词未保留标题/
  摘要中的核心技术名词与动作。新增 `focused_core_terms` 种子策略，真实 5/5 查询
  完成，5 件已知相关专利全部进入 Top-3，Macro/Micro Recall@3 为 `1.00/1.00`。
- 正式查询规划 Prompt 只增加“保留核心技术名词和操作、不同对象 + 操作分别查询、
  避免近义重复”的最小规则；不引入第二检索源、词典、IPC 猜测、并发或新依赖。
  本轮真实外部耗时 `162.946s`，因查询数和外部响应条件不同，不宣称时间效率提升。
- `status --summary` 新增状态、下一动作、总耗时、最慢阶段、检索/降级/阻断、
  审核状态和关键 Artifact 摘要；完整 `status` JSON 合同保持不变。
- 首次人工选择仍必须传 `resume --response`；选择阶段完成后，后续失败恢复可只传
  `--run-id`，避免重复维护无效选择文件。
- 新增摘要路由、可选恢复参数和定向召回回归；全量自动化增至 `135/135`。
- 默认配置示例和本地实际 API 模型由旧版 `qwen-plus` 切换为
  `qwen3.7-plus`；Qwen Adapter 对严格 JSON 请求显式关闭混合模型默认思考模式，
  修复首次完整 Run 的真实超时，不提高本地超时预算。
- 新增同代码、同输入快照、同 `strict` 合同的真实模型 A/B：3.7 的 Claims/材料定位
  feature 为 `12/5`，基线为 `7/3`，Warning/从属项为 `6/10` 对 `5/5`；3.7
  结构化交底书约长 21%、模型阶段约慢 22%。两边 CNIPA 均全量零结果，不能比较
  召回、新颖性或创造性，结论限定为单 Case 有代价质量提升。
- 项目所有者决定后续直接使用 `qwen3.7-plus`，不增加跨 Case 模型泛化测试。3.7
  Run 的 5 个 Claim–Evidence feature 经 owner-accepted GPT 逐项复核均为
  `SUPPORTED`；DOCX 自动规则与 GPT 逐页 `3/3` 检查通过。两类复核均不构成专利
  专业审核或法律意见。
- 权利要求质量、CNIPA 初始召回基准、DOCX 视觉 QA 和本轮定向质量改进均已进入
  GitHub `main`；本轮不创建 Tag、GitHub Release 或 ZIP。
- 新增 `qa-docx`：在 Runner 外通过 LibreOffice/Poppler 输出 PDF 与逐页 PNG，自动检查
  DOCX 打开、页数、空白页、页边溢出、中文文本保留和中文渲染字体证据；不调用
  Qwen/CNIPA，不修改原 Run。
- 新增 `docx_visual_review_v1`，以 DOCX SHA-256 绑定 GPT/人工逐页复核并要求全页
  覆盖；自动规则通过但未逐页看图时保持 `manual_review_required`，不得冒充视觉通过。
- DOCX 导出新增已安装 CJK 字体回退并在新 Run Manifest 记录实际字体；标题保持与
  后续段落同页，表格行禁止跨页拆分。脱敏 Fictional DOCX 的 2 页、657/657 中文
  字符和 GPT 逐页复核通过。
- 新增 7 项 DOCX/CLI 回归，全量自动化由 127 项增至 134 项；Pillow 由既有间接依赖
  显式提升为项目直接依赖，锁文件版本与 Hash 未发生升级。
- 新增 `benchmark-cnipa`、3 个公开主题/5 件已知相关专利的种子集和 Fixture/真实双模式 Recall@K 报告；结果包含输入 Hash、查询预算、耗时、外部完整性、Macro/Micro Recall 和明确法律边界。
- 真实 baseline Macro/Micro Recall@3 为 `0.50/0.40`；同义词扩展召回下降，特征组合召回持平但更慢，上下位概念发生超时且召回更低，因此不把任何扩展策略接入正式 Runner。分类号辅助因当前 Adapter 无 IPC/CPC 字段合同保持不可测。
- 新增 6 项基准与 CLI 回归，全量自动化由 121 项增至 127 项；报告绑定基准/Fixture Hash 且拒绝覆盖既有证据，真实报告只保存在被 Git 忽略的 `outputs/`，文档记录聚合指标和 SHA-256。
- 新增 `disclosure_evidence_review.json/.md`：为技术问题、技术方案、有益效果和具体实施方式记录稳定段落 ID、源文件 Hash、解析行号及候选摘录；候选定位不自动判定材料支撑。
- Claim–Evidence 候选位置同步增加稳定段落 ID；两类定位 Artifact 进入 Run Manifest、Status、无外部调用 `revalidate` 和 `prepare-revision` 工作区。
- Claim Validation 升级为 `claim_validation_v2`：失败关闭正文显式起始编号/`claim_number` 不一致、引用编号/`depends_on` 不一致、保护主题/`claim_type` 漂移和无新增限定的从属项；正文未显式编号时由渲染器确定性补齐。含混用语、可能不清楚的在先基础和低词面对应保持为人工复核 Warning。
- Claims Prompt 新增引用基础、稳定术语和保护主题一致性约束；全量自动化由 118 项增至 121 项，不增加自动材料支撑或法律结论。
- 新增 `prepare-revision`：校验父 Run Manifest 后，在被忽略的 `outputs/revisions/` 创建可编辑 Artifact、集中问题摘要、Claim–Evidence 定位表、工作区 Hash 和完整离线复验命令；拒绝覆盖已有目录或写出配置的 `outputs_dir`。
- 新增 `record-review`：将外部逐 feature 审核保存为独立、带 Hash 的记录；严格绑定 Run 输入与 Claims，校验 feature 全覆盖和 PASS/REWORK 一致性，不修改原 Run，不验证审核者资质，也不接受法律意见标记。
- 新增执行顺序、路径判断和材料外技术效果 REWORK Fixture，确认含 `UNSUPPORTED/PARTIAL` feature 的伪整体 PASS 失败关闭；全量自动化由 112 项增至 118 项。
- V1.1.0 strict 质量与时间效率改进已合并到 GitHub `main`，并完成本地 `main` 同步与状态文档收口；公开版本仍为 `v1.0.2`，本次不创建新 Tag、GitHub Release 或 ZIP。
- 后续优先级表已移除完成的真实 strict 跑通、最小阻断修复、同 Case 复验和 3 Case 稳定性确认，只保留回归守护、已复现错误 Fixture、人工定位效率、DOCX 视觉 QA、平台矩阵和高级能力评估。
- 新增 `revalidate` CLI：基于已完成父 Run 创建独立修订 Run，在输入快照、CNIPA 证据一致性和父 Manifest Hash 校验通过后复用外部证据；父 Run 不变，Qwen/CNIPA 新调用计数均为 0。
- 新 Run 生成 `claim_evidence_review.json/.md`，按 feature 汇总 Claims、Claim Plan、差异特征和带解析文本行号/源文件 Hash 的候选材料位置；词面匹配不自动冒充语义支撑结论，发布状态保持人工复核必需。
- `run.json.stage_timings` 新增阶段级尝试、毫秒级时间、耗时和完成/失败结果；修订 Run 的父 Run 与复用 Artifact Hash 同步写入 Status 和 Manifest。
- 全量自动化增至 `112/112`；compileall、Repository verifier、Fake `strict` 完整路径和无外部调用修订复验通过，未执行新的真实 Qwen/CNIPA 调用。
- 对两个现有 `REWORK` 父 Run 完成最小文书修订并生成复验 Run `20260720122906-9c6dd159-rework`、`20260720122906-98cb63a9-rework`：Quality Gate、Claim Validation、13 项 Manifest Hash、DOCX CRC/打开检查全部通过，新外部调用均为 `0/0`，阶段总耗时分别约 `1.002s`、`0.996s`。
- 修订后 Claim–Evidence 审核包覆盖全部 `4/4`、`5/5` feature，Agent 逐项材料对照未再发现原 REWORK 中的顺序、效果、路径判断或原子性扩写；该结论只作为人工确认前的预审证据，Run 的发布状态仍保持 `human_claim_evidence_review_required`。
- 使用独立 GPT 审核包完成第二视角只读复核：两个 Case 分别 `4/4`、`5/5` feature PASS，整体 Verdict 为 `PASS`、阻断数为 `0`、`legal_opinion_provided=false`；复核原文 SHA-256 为 `17875f3685e113e47730265be2e5b276e67c5d755518174d65bdf067a1e52749`。该模型复核不能冒充人工或专利专业人员放行。
- 项目所有者明确接受上述独立 GPT 复核作为本项目材料支撑 Gate 的等效确认，3 个业务 Case 的项目级稳定性结论更新为 `3/3 PASS`。该接受记录不改写不可变 Run 内的 `human_claim_evidence_review_required`，也不表示人类专利专业人员已审核或形成法律意见。
- 为两个现有 `REWORK` 真实父 Run 生成本地 Claim–Evidence 审核 Run；全部 feature 均获得候选定位，外部调用均为 `0/0`，但草案未修改且人工发布结论仍为待审核。
- 完成 3 个结构不同脱敏业务 Case 的真实 `strict` 覆盖：执行覆盖 `3/3`，人工材料支撑通过 `1/3`；新增 Evidence/可靠性回放 Case 与多模态路径安全 Case 均因实现级语义误写判 `REWORK`，不以自动通过冒充稳定性完成。
- Claim Validation 新增 `no_internal_feature_id_in_text`，阻断 Claim Plan 的 `TF-*` 内部标识进入最终权利要求正文。
- 定量事实检查扩展到材料外裸数字；结构化交底书新增示例字面量门禁，阻断材料未提供的命名数据集、字段值等引号示例。
- Claim Plan 与 Claims 提示禁止把材料中并列动作强化为并行、并发、同步、原子、固定顺序、短路或“唯一权威”关系。
- 全量测试增至 111 项；新增门禁可重新判定旧错误制品，但多 Case 证据仍证明人工源码/材料支撑复核不可取消。
- Claim Plan 直接接收原始 `CASE MATERIALS`；交底书、Claim Plan 和 Claims Prompt 明确禁止把派生摘要当作新增技术细节的事实来源，并限制示例参数和保护范围强化词。
- 同输入真实业务 `strict` Run `20260720102714-c62283c1` 使用真实 Qwen/CNIPA、无 Fixture/best-effort，取得 2 条可比较记录，完成 4 项 Claims、0 Issue、11 个有效 Hash 和可打开 DOCX；人工材料支撑复核通过，但从属保护层次仍可优化。
- Fictional 外部 smoke 证明 Prompt 约束不能替代语义支撑复核：一条 Run 被无来源定量值硬阻断，最终自动通过 Run 仍含材料外“加权、实时、比值和预算定义”，人工判定 `REWORK`。
- 新增 `STRICT_STABILITY_MATRIX.md`；Fictional Demo 不计入业务 Case。后续已补齐两个脱敏业务输入，当前执行覆盖 `3/3`、人工质量通过 `1/3`。
- 校准 `strict` 质量门禁：真实性、支撑、依赖、候选特征和安全问题继续阻断；可无损格式差异改为带审计记录的确定性规范化。
- Claim Plan 的推荐类型按实际独立项规划规范化；Claims 的整数标量依赖规范化为整数数组；其它错误类型继续拒绝。
- 从属项未新增高层 feature_id 改为人工核对 Warning，避免高层特征粒度误杀参数、顺序、组件关系和实现细节限定；规划覆盖和依赖错误仍阻断。
- 结构化交底书支持将非空字符串数组合并为段落并记录字段与元素数；混合类型、空数组、额外字段和禁止内容仍拒绝。
- 同输入真实 `strict` Run `20260720100907-c62283c1` 使用真实 Qwen/CNIPA、无 Fixture、无 best-effort，完成 4 项 Claims、0 Issue、DOCX 和 11 个有效 Artifact Hash，最终 `completed_with_warnings`。
- 全量测试增至 110 项；Fake `flow_first`、Fake `strict` 和 Repository verifier 全部通过。
- 将 V1.1.0 路线收敛为“先保证流程完整”：复用现有测试和 Run 证据，先跑通 1 个真实 `strict` Case，只修复实际阻断，再扩展到少量不同 Case。
- 开发计划新增阶段 8，项目状态和工作流模式同步最小完整流程、`codex/strict-real-validation` 分支与 V1.1.0 冻结条件。
- Claim–Evidence、深层语义检查、专业评分平台、DOCX 自动视觉 QA 和平台矩阵明确后置，避免在完整流程跑通前引入复杂度。
- 修正文档在 Bootstrap 后未激活 `.venv` 却直接调用系统 `python` 的问题，补充跨平台激活方式和显式虚拟环境解释器路径。
- 统一 CNIPA 全失败在 `strict` 与 `flow_first` 下的不同语义，避免把默认模式错误描述为状态码 `23` 停止。
- 将设计说明、项目状态、阶段结果和 Windows 计划同步到 V1.0.2、106 项测试、公开 Release 与真实 `flow_first` 验收现状，并把旧版本结论明确标记为历史阶段证据。
- 文档明确下一阶段以 `strict` 真实 Qwen + CNIPA 端到端验收为主，记录与现有 `flow_first` 真实证据的边界。
- 新增建议开发分支、V1.1.0 目标、优先改进项、至少 3 个脱敏案例要求以及 strict 验收矩阵。
- 项目状态补充公开仓库和 V1.0.2 Release，并修正冻结阶段遗留的未推送描述。

## 1.0.2 - 2026-07-19

- 新增 `flow_first` 与 `strict` 两种工作流模式，默认改为 `flow_first`；模式写入 Run并在 Resume 中保持不变。
- `flow_first` 对候选专利点、检索词、CNIPA 全失败、差异分析、交底书、Claim Plan、Claims 和首次 Claim Validation 提供可审计 best-effort 恢复；真实 CNIPA 全失败不会自动使用 Fixture。
- Manifest 新增工作流模式、best-effort 事件和分类；首次 Claims 校验失败时保留初始校验报告。
- 新增 `docs/WORKFLOW_MODES.md`，对比两种模式、列出共同硬边界和 best-effort 待优化项。
- 实施原生 Windows W1–W3 与 Python 3.13 实机验收：新增跨平台 `bootstrap.py`/`run_demo.py`、PowerShell 薄入口和原 `.sh` 薄包装。
- Windows Bootstrap 拒绝 MSYS/MinGW Python 冒充标准 Windows Wheel 环境，优先使用 `py -3` 原生 CPython，并兼容 `.venv/Scripts`、`.venv/bin` 布局。
- Doctor 新增平台类型、npm、`mmdc.cmd`、项目本地 Puppeteer Chrome 和 Windows 字体注册表探测；Playwright Chromium 检查保持独立。
- 新版 npm 阻止 Puppeteer postinstall 时，Bootstrap 显式执行锁定包的浏览器安装入口；未运行 `npm audit fix`，8 个上游告警保持记录。
- Python 子进程和 PowerShell 入口统一 UTF-8；普通 Windows 用户缺少 symlink 权限时保留其它路径安全断言。
- 全量测试由 84 项增加到 100 项；compileall、Repository verifier、干净源码包 Delivery verifier、Windows Mermaid PNG smoke、默认 `flow_first` 与显式 `strict` 完整 Fake 中断/Resume Demo 均通过。
- Windows 最终 Fake Run `20260719105432-841ec752` 完成 6 项 Claims、0 个 Claim Validation Issue、Markdown、DOCX 和 SHA-256；Fixture 明确保持非真实外部证据。
- 候选专利点新增确定性事实约束，移除材料中无依据的定量值、已验证性能和无检索依据的现有技术结论；保留原始模型响应和结构化审计报告。
- `flow_first` 结构化交底书对仅包含无依据定量值的失败执行一次确定性纠正并重新检查；其它法律结论、未知公开号/链接和来源问题继续失败关闭。
- CNIPA 查询规划补充相关宽化词，Adapter 对页面导航导致的 Execution Context 瞬态错误重试一次。
- Windows 真实端到端 Run `20260719115206-841ec752` 使用真实 `qwen-plus` 和真实 CNIPA，未使用 Fixture；取得 7 条可比较记录，Quality Gate、5 项 Claims、Claim Validation、DOCX 和全部 Manifest Hash 通过，最终为 `completed_with_warnings`。
- `scripts/build_delivery.py` 在没有 `.git` 元数据的正式源码包中支持安全过滤源码树，并在生成后解压运行 Delivery verifier；有 Git 时继续要求干净 commit。
- 全量测试由 100 项增加到 106 项；真实验收脱敏证据见 `docs/REAL_EXTERNAL_VALIDATION.md`。
- 新增 `docs/PATENT_DRAFTING_AGENT_DESIGN.md`，按照完整 Agent 设计说明书结构记录 1.0.2 的定位边界、分层架构、输入与数据合同、人工中断/Resume、CNIPA 检索语义、结构化交底书、Claim 工作流、可靠性、状态恢复、验收、安全和后续扩展。
- 文档中的“已实现”能力以当前 CLI、Runner、Adapter、Pydantic 合同、测试和冻结状态证据为准；前端、第二检索源、支撑矩阵、法律结论和多 Agent 等继续明确为非目标或后续阶段。

## 1.0.1 - 2026-07-17

- 修复源码交付包模式先过滤 `runs/`、`.venv/`、`node_modules/` 等禁止目录，导致禁止项检查误报通过的问题；同时将 `dist/` 和 Puppeteer 本地缓存纳入禁止目录。
- 修复 `.env.example` 因文件后缀和显式条件被排除在密钥形态扫描之外的问题。
- 限制 Run ID 为 `runs_dir` 下的单一安全目录名，拒绝绝对路径、路径分隔符、`.`、`..` 和符号链接逃逸。
- Doctor 的 Python 版本判断与项目合同统一为 `>=3.12,<3.15`。
- CLI 与中文文档明确 Fixture 回退语义：只有显式演示授权时，真实 CNIPA 零结果或失败且无记录才使用带标记的 Fixture。
- 新增原生 Windows 兼容重构方案；当前只规划、不实施，正式支持平台仍为已验证的 Apple Silicon macOS。
- 新增基于干净 Git commit 的跨平台交付归档脚本，固定顶层目录、UTF-8 文件名、文件模式、ZIP CRC 和 SHA-256。
- 新增 7 项回归测试；全量测试由 77 项增加至 84 项。compileall、双 verifier、Fake Doctor 和完整中断/Resume Demo 通过。
- 冻结提交后生成 `1.0.1` ZIP 与 SHA，并在仓库外解压复验；未调用真实外部能力、未 push。

## 1.0.0 - 2026-07-17

- 冻结独立交付候选，版本统一更新为 `1.0.0`，支持 Python `>=3.12,<3.15`。
- 新增根 `LICENSE`、带发行包 Hash 的 `requirements.lock`、中文 `docs/DELIVERY_GUIDE.md`。
- 新增 `scripts/verify_delivery.py`，检查交付必需文件、禁止内容、许可证、来源提交、绝对路径、明显密钥、依赖锁、核心合同、CLI 和版本。
- 新增 `scripts/bootstrap.sh` 与 `scripts/run_demo.sh`，不创建 `.env`，不下载 vendored Skill，失败返回非零。
- Node 安装统一使用 `package-lock.json` + `npm ci`；Puppeteer 缓存固定到被忽略的项目本地目录，修复用户级损坏缓存阻断干净安装的问题。
- README、QUICK_START、Delivery Guide、第三方声明、配置注释和 CLI 帮助统一为中文。
- 新增真实模式缺配置和无效专利点选择两个小型失败关闭回归；完整测试由 75 项增加到 77 项。
- Python 3.12/3.13/3.14 验证通过；Python 3.13 干净目录完成锁定安装、77 项测试和完整 Fake 中断/Resume Demo。
- 真实 Qwen smoke 通过；真实 CNIPA smoke 返回诚实 `zero_results`，未将零结果解释为查新结论。
- 记录 `npm ci` 的 8 个非阻断上游依赖告警，不执行 `npm audit fix`，不升级 vendor 业务依赖。

## 未发布 - 结构化交底书输出 V0.3.5 - 2026-07-17

- 新增轻量 Pydantic `DisclosureSections` 合同：7 个非空必要字符串字段和可选 `drawing_description`；拒绝额外字段、非字符串、Markdown 标题/代码围栏和解释性前言。
- 新 Run 的交底书主路径改为严格 JSON → Pydantic 校验 → 最多一次缺失字段定向补全 → 确定性 Markdown → 一次基础内容检查；不再调用 Markdown 标题识别、等价映射、围栏规范化、章节插入或模型全文自检/重写。
- `disclosure_sections.json` 成为主业务 Artifact；固定生成 `disclosure.md` 和可选 `disclosure.docx`，Manifest 记录结构化/派生 Artifact Hash 与 `derived_from`。V0.3.5 不生成 Mermaid。
- 基础检查只阻断空核心字段、无来源实测数字、零/部分检索错误结论、未知公开号/链接和确定法律结论；一般专业优化与 DOCX 视觉检查仅记录 Warning。
- 历史 Markdown Run 改为只读兼容：`status` 和已有 Artifact 可查看，不迁移、不重写、不继续 Resume；Legacy 代码不作为新 Run 降级路径。
- 更新 Fake Adapter 与回归测试；75 项测试通过，其中 27 项覆盖结构化合同、精确单次补全、固定渲染、Legacy 零调用、基础检查、下游 Claims/Validation/Hash 和历史只读。
- Fake 完整 Run `20260717155642-841ec752` 完成 6 项 Claims、Validation、Markdown、DOCX 和 Hash，状态 `demo_completed_with_fixture` 且明确不代表真实外部成功。
- 唯一真实 Pilot Run `20260717155836-c62283c1` 使用真实 Qwen、真实 vendored CNIPA、固定 `PP-002`，未使用 Fixture；CNIPA 5 条 `zero_results`、2 条 `tool_error`，聚合 `partial_no_records`。
- 真实结构化字段一次完整且无需补全；Markdown 围栏数 0；生成 4 项方法/系统独立与从属 Claims；Claim Validation 通过；Markdown/DOCX/JSON Hash 完整；最终 `completed_with_warnings`。
- Pilot Verdict 更新为 `PILOT_PASS_WITH_ISSUES`，具备进入独立交付包验收阶段的条件；保留外部检索和专业审核 Issues。

## 未发布 - Markdown 结构规范化 V0.3.4 - 2026-07-17

- 在首次交底书语义检查和补全合并后的再次语义检查前共用轻量 Markdown 结构规范化；只删除首个非空行上的唯一未闭合 <code>```markdown</code>、<code>```md</code> 或 <code>```</code> 外层包装，正文逐字节保持不变。
- 正常无围栏或成对围栏保持 `not_needed`；正文中部、嵌套、交错及 Mermaid/Python/JSON 等不明确结构统一返回 `ambiguous_markdown_fence`，记录 `fence_count` 与 `first_fence_line`，不猜测闭合或删除。
- Run 新增 `markdown_normalization`，分别记录首次与合并后检查、原始/规范化路径、SHA-256、是否改变内容和 `not_needed | normalized | failed`；原始文件不被覆盖，普通日志不记录正文。
- 已有一次补全响应可在实际缺失字段完全兼容时复用；恢复路径不会发起第二次补全。新增 12 项规范化回归后共 74 项测试通过，Fake 外层未闭合围栏流程只补全 1 次并完成 6 项 Claims、Validation 和 Export。
- 仅恢复现有真实 Run `20260717145207-c62283c1` 一次；没有新 Run、Qwen 新调用、CNIPA 重复、差异分析重复或 Fixture。原 CNIPA 查询与差异分析 Hash 均保持不变。
- 真实原稿的唯一未闭合标记位于第 72 行且为正文中部 `mermaid` 围栏，并非允许删除的外层包装；规范化以 `ambiguous_markdown_fence` 安全停止，原稿 Hash `be76a38b...209b4` 保持不变，规范化 Hash 不存在。
- 真实有效交底书、Claim Plan、Claims、Validation 和 Export 仍未生成；最终状态 `failed`、Pilot Verdict `PILOT_BLOCKED`，不具备独立交付包验收条件。

## 未发布 - 交底书章节恢复 V0.3.3 - 2026-07-17

- 新增交底书缺章单次定向补全：只请求实际缺失字段，要求结构化 JSON、非空正文和精确字段集合；已有非空章节不覆盖，按标准章节顺序确定性插入后重跑同一语义合同。
- Run 新增 `disclosure_section_recovery`，记录 `attempted`、补全前后缺失章节、实际恢复章节和 `not_needed | passed | failed`；补全失败统一为 `section_recovery_failed`，不会笼统记录为 Qwen 连接错误。
- 首次交底书原稿、补全原始结构化响应和结构化错误仅保存在 Git 忽略的 Run；补全最多调用一次，失败后 Resume 不会重复补全、CNIPA 或差异分析，也不会重写整篇交底书。
- 新增 17 项补全回归，自动化测试由 45 项增至 62 项；compileall、全量 unittest、repository verifier、Fake doctor 均通过。显式 Fake 缺章流程单次补全成功，生成 6 项方法/系统 Claims，Claim Validation 与 Export/Hash 通过并明确标记 Fixture。
- 唯一真实确认复用 Run `20260717145207-c62283c1`、固定 `PP-002` 和既有真实 CNIPA 证据；未创建新 Run，未重复 CNIPA、差异分析或查询，未使用 Fixture。
- 真实 Qwen 返回了 `technical_field`、`beneficial_effects`、`embodiments` 三个非空字段。确定性合并恢复 `TECHNICAL_FIELD`，但原始交底书存在未闭合 Markdown 代码围栏，导致后插入的 `BENEFICIAL_EFFECTS` 和 `EMBODIMENTS` 未被语义解析器识别；Run 按合同停止且未进行第二次补全。
- 真实 Claim Plan、Claims、Claim Validation 和 Export 仍未运行；检索聚合保持 `partial_no_records`，Pilot Verdict 保持 `PILOT_BLOCKED`，不具备独立交付包冻结条件。

## 未发布 - 部分检索恢复 V0.3.2 - 2026-07-17

- 新增 `prior_art/query_results.json`：每条 CNIPA 查询完成后立即原子写入稳定 `Q-*`、状态、命中数、耗时、脱敏错误和完成时间；Resume 跳过已完成项并只继续未完成查询。
- 统一检索聚合状态为 `complete_with_records`、`complete_zero_results`、`partial_with_records`、`partial_no_records`、`failed`；只有全部查询外部失败且无正常完成证据时才阻断。
- `partial_with_records` 使用已获得记录继续比较；`partial_no_records` 进入 `search_incomplete_no_comparable_prior_art`，保留目标特征和 Claim drafting candidates，清空比较与候选区别特征并继续下游。
- 部分检索限制确定性写入差异分析、交底书、Claim Plan、Claims 非正文元数据/说明、Claim Validation、自检与导出清单；权利要求正文不包含检索状态或法律判断。
- 新增离线 Mock 覆盖逐条落盘、中断保留、Resume 去重、五态聚合、部分有/无记录继续、完全故障停止、错误脱敏、Fixture 不自动启用和历史读取；自动化测试由 40 项增至 45 项。
- 单次真实复跑 Run `20260717145207-c62283c1` 使用真实 Qwen、真实 vendored CNIPA、固定 `PP-002`，未使用 Fixture；7 条查询为 5 条 `zero_results`、2 条 `timeout`，聚合 `partial_no_records` 并成功继续到差异分析和交底书预览。
- 真实交底书生成返回内容缺少 `TECHNICAL_FIELD`、`BENEFICIAL_EFFECTS`、`EMBODIMENTS` 三个必需语义章节，Run 在 `generate_disclosure` 停止；未恢复、未创建第二个 Run，Pilot Verdict 保持 `PILOT_BLOCKED`。

## 未发布 - 真实案例阻断修复 V0.3.1 - 2026-07-17

- 零可比较记录时确定性进入 `no_comparable_prior_art`：保留目标特征，清空比较与候选区别特征，并生成仅来自本方案的 Claim drafting candidates。
- Claim Plan 在该限制模式下仍可继续，但携带检索限制 Warning；Fake 全零结果回归完成到 6 项方法/系统 Claims、Claim Validation 和 `completed_with_warnings`。
- 扩大禁止性结论检查，防止无比较记录时将“未披露、区别于现有技术、新颖性、创造性”等表述写入差异分析、交底书、Claim Plan 或 Claims。
- 以轻量标题规范化器替代固定“## 五/## 六”字面合同；必需章节按语义枚举识别，附图说明可选，支持中文/阿拉伯编号、常见等价标题、括号、冒号和附加章节。
- 新增脱敏真实 Pilot 章节结构 Fixture；真正缺失或空章节时记录 `semantic_contract_error`、准确缺失章节，并把原始无效 Markdown 仅保存到忽略的 Run 目录。
- 自动化测试由 37 项增至 40 项；compileall、全量 unittest、repository verifier、Fake doctor 均通过。
- 唯一一次真实复跑 Run `20260717143158-c62283c1` 使用真实 Qwen、真实 CNIPA、固定 `PP-002` 且未使用 Fixture；CNIPA 聚合状态为 `zero_results` 与 `timeout`，在 `search_prior_art` 形成新的外部阻断，未重跑。
- 当前 fatal mixed-status 搜索分支未在抛错前持久化逐条查询结果；该证据保全问题留作后置项，本阶段不扩大修复范围。Pilot Verdict 保持 `PILOT_BLOCKED`。

## 未发布 - 真实案例 Pilot V0.3 - 2026-07-17

- 使用 16 个真实实现来源整理脱敏 Markdown Case，完成 5,659 有效字符的结构化输入验证。
- 执行真实 `qwen-plus` 与真实 CNIPA Pilot；7 条正式查询均为 `zero_results`，未使用 Fixture。
- 修复真实 CNIPA 全零结果被错误提升为 `SearchError` 的通用缺陷；该路径现在保存真实结果并以 Warning 继续。
- 修复无可比较记录时差异分析仍强制解析模型公开号占位，以及搜索 Warning 被后续自检覆盖的问题。
- 新增零结果完整流程、零记录比较占位和 Warning 保留回归覆盖。
- Pilot 在 `generate_disclosure` 阶段因语义 Markdown 合同失败停止，Verdict 为 `PILOT_BLOCKED`；没有为案例调整 Prompt、创建第二个 Run或进入后续质量优化。
- 新增脱敏总结 `docs/pilots/QUALITY_CENTER_REAL_CASE_PILOT_V0_3_SUMMARY.md`；完整 Case、运行产物和观察包保持 Git 忽略。

## 0.2.0 - 2026-07-17

- 在现有阶段式 Runner 中加入 `analyze_prior_art_differences`、`build_claim_plan`、`draft_claims` 和 `validate_claims`，每阶段完成后持久化并支持恢复跳过。
- 新增项目自有 `difference_analysis`、`claim_plan`、`claim_drafting` Prompt，不修改 vendored Skill。
- 新增 `difference_analysis.json`：稳定 `TF-*` 特征、逐项披露状态、候选区别技术特征、建议 Claim Role、Fixture/zero-result 限制；未知模型公开号被清理。
- 新增 `claim_plan.json`、`claims.json`、`claims.md` 和 `claim_validation.json`；当前虚构 Demo 生成方法和系统权利要求草案。
- 确定性 Claim Validation 覆盖连续编号、独立/从属依赖、引用存在与顺序、循环、空文本、新增特征、Claim Plan 必要/从属特征、规划类型、未知特征、公开号/链接、法律结论和无来源定量结果。
- 新 Artifact 纳入 `manifest.json` SHA-256；Fixture 状态透传到差异分析、Claim Plan 和 Claims 元数据。
- 阶段 1 Run 保持可读且无需迁移；回归测试覆盖新阶段恢复去重和旧状态读取。
- 修正定量事实检查对紧邻中文的百分比（如“提升37%”）漏检问题。
- Fake 完整流程生成 5 个目标特征、4 个候选区别特征、2 项独立权利要求规划和 6 项方法/系统权利要求，Claim Validation 通过。

## 0.1.1 - 2026-07-17

- 将阶段 1 收口为可脱离 Claude Code、Cursor 和 Codex 运行的本地 Agent 流程基线，不扩展阶段 2 能力。
- Run 创建时保存带 Hash 的输入快照；恢复不再依赖原始 Case 路径，并拒绝被修改的快照。
- 为每个输入文件记录 `parsed`、`empty`、`unsupported` 或 `failed`、有效字符数和输出/错误；总内容不足时在调用 Qwen 前停止。
- CNIPA 每次查询结构化区分命中、零结果、超时、网络、WAF/验证、工具和解析错误；零结果不再抛成统一故障。
- Fixture 仅允许显式授权，按零结果、传输故障或工具故障标记原因；Fixture/Fake Run 使用 `demo_completed_with_fixture`。
- 基础自检阻断明显事实失真；无来源已实测数字在一次修订中删除或改为定性描述；一般 Skill 建议只作为 Warning。
- DOCX 状态拆分为请求、生成、配置字体、渲染检查和视觉 QA；未执行视觉检查时保持 `not_run`。
- `smoke-cnipa` 不再要求 Qwen 配置；`doctor --skip-qwen` 将 Qwen 配置和连通性均标为 `skipped`。
- 核心状态收口为等待选择、完成、带 Warning 完成、Fixture Demo 完成和失败。
- 自动化回归覆盖 Qwen、CNIPA、Runner、快照恢复、空材料、Fixture 授权、质量阻断与 DOCX 必需/可选失败路径。

## 0.1.0 - 2026-07-17

- 初始化独立 Python Git 项目和安全忽略规则。
- vendoring `patent-disclosure-skill` 固定版本并保留 MIT License。
- 增加 Qwen OpenAI-compatible JSON Adapter、真实 smoke 和安全错误处理。
- 增加 CNIPA Adapter、统一字段、去重、真实 smoke、明确零结果错误和 Fixture/Fake 路径。
- 增加 Markdown/TXT、DOCX/PPTX、文本 PDF 解析 Adapter，并验证上游示例 DOCX/PPTX。
- 增加持久化阶段 Runner、专利点选择中断/恢复、输入 Hash 保护、CLI 与分类型退出码。
- 增加虚构 Demo、Fake 离线完整路径、真实 Qwen 完整 Demo 和显式 CNIPA Fixture 回退证据。
- 增加 Markdown/DOCX 导出、公式图片、Mermaid 标签兼容包装和 `standard_business_brief` 版式处理。
- 增加 12 项项目单元测试、3 项上游 CNIPA 单测、3 项上游表格解析测试和仓库验证脚本。
- 增加轻量 Harness：仓库约束、项目状态、开发计划、后置项、第三方声明和仓库自检入口。
