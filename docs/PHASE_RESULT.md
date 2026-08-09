# PATENT_DRAFTING_AGENT_FOCUSED_QUALITY_IMPROVEMENTS_2026_07_20

> **文档职责**：本文件保留按阶段追加的历史实施与验证证据，不是当前项目状态或
> 待办入口。当前结论见[项目状态](PROJECT_STATUS.md)，未完成事项见
> [未来改进](FUTURE_IMPROVEMENTS.md#只保留未完成事项)，分类导航见
> [文档与仓库导航](README.md)。

## 本轮结论

本轮只修复已复现的问题，没有扩展产品边界。CNIPA baseline 的 3 件漏检均可由
标题/摘要中的核心技术名词与动作找回，确认问题位于查询规划，不是 Adapter 丢记录。
新增定向种子策略后，真实 5/5 查询完成，5 件已知相关专利全部进入 Top-3，
Macro/Micro Recall@3 从 `0.50/0.40` 提升到 `1.00/1.00`。

正式 Runner 只增加保留核心技术名词与操作、覆盖不同对象 + 操作、避免近义重复的
Prompt 规则。没有增加第二检索源、词典、IPC 猜测、并发、新依赖或平台。真实外部
耗时为 `162.946s`，但查询数由 3 条变为 5 条且外部响应条件不同，因此只确认召回
改善，不宣称时间效率提升。

CLI 新增 `status --summary`；首次人工选择仍必须提交响应，选择完成后的后续失败
恢复不再要求重复传入选择文件。完整状态 JSON、Run 快照、Manifest Hash、真实/
Fixture 分类和法律边界保持不变。本轮没有调用 Qwen，真实 CNIPA 报告和运行材料
保持在 Git 忽略目录。

---

# PATENT_DRAFTING_AGENT_DOCX_VISUAL_QA_2026_07_20

## 结论

DOCX 质量检查已从“文件生成并可打开”提升为独立、可审计的逐页验收。新增
`qa-docx` 在 Runner 外完成 DOCX → PDF → PNG，不调用 Qwen/CNIPA、不修改原 Run；
渲染、自动版式规则和 GPT/人工逐页复核保持三个独立状态。

本阶段先真实复现默认配置字体缺失时中文全部变为方框，再修复导出字体回退与渲染
字体可见性。脱敏 Fictional DOCX 的最终 2 页中文清晰，自动检查和 GPT 逐页复核均
通过。阶段状态为 `DOCX_VISUAL_QA_PASS_CURRENT_RENDERER`，不扩大为 Word/WPS 或
Windows 跨平台保证。

## 实现

- 新 Run 在配置字体未安装时选择一个本机已安装 CJK 字体，并在 Manifest 记录配置
  字体、实际字体及是否回退；不自动下载或安装字体。
- 标题设置 `keep_with_next`/`keep_together`；表格首行重复，全部表格行设置
  `cantSplit`，减少孤立标题和行内跨页断裂。
- 自动检查：DOCX CRC/打开、PDF/PNG 页数、空白页、页边溢出、中文字符保留和 PDF
  中文字体证据。
- 未提供逐页复核时保持 `manual_review_required`；复核 JSON 必须绑定 DOCX
  SHA-256 并逐页全覆盖，GPT 与普通人工身份分开记录。
- 报告明确限定为渲染与版式，不提供材料支撑、新颖性、创造性或法律结论。

## 真实渲染证据

- 脱敏 DOCX SHA-256：
  `03687789f4b9441b5c4d35956ced10a48dc71ee4126fa1bd3fdd5b2b481147c8`；
- 来源：Fake `strict` Run `20260720162509-841ec752`，Fixture 分类保持明确；
- 页数：PDF `2`、PNG `2`；
- 中文字符：源 DOCX `657`、渲染 PDF `657`，保留率 `1.0`；
- 空白页 `0`，页边溢出 `0`；
- PDF 中文字体证据包含 Hiragino、STSongti 和 Arial Unicode；
- GPT 实际检查 2/2 页，逐页 PASS，最终 `visual_qa_status=passed`；
- 第二页只包含完整“具体实施方式”章节，版面较疏但不是空白页、裁切或异常断裂。

## 回归

- focused DOCX/CLI 测试：`14/14 PASS`；
- 全量测试：`134/134 PASS`；
- compileall：PASS；
- Repository verifier：PASS；
- `git diff --check`：PASS；
- 真实 Qwen/CNIPA 新调用：`0/0`。

## 边界

- `qa-docx` 保持在 Runner 外，正常 Run 不因本机缺少 LibreOffice/Poppler 而增加核心
  运行复杂度；
- 当前视觉结论只对实际检查的 DOCX Hash 和渲染组合有效；
- Windows、Microsoft Word 和 WPS 的字体与版式仍需平台矩阵；
- GPT/人工视觉 PASS 只确认可读性和版式，不替代专利专业人员审核。

完整使用与复核合同见 [`DOCX_VISUAL_QA.md`](DOCX_VISUAL_QA.md)。

---

# PATENT_DRAFTING_AGENT_STRICT_STABILITY_VALIDATION_COMPLETE_2026_07_20

## 结论

3 个结构不同的脱敏业务 Case 已完成真实 `strict` 执行覆盖和项目级材料支撑 Gate，结论为 `3/3 PASS`。其中一个 Case 通过人工材料支撑复核；另外两个 Case 经最小修订、零外部调用复验、Agent 逐项预审和独立 GPT 第二视角复核后，由项目所有者明确接受独立 GPT 结果作为本项目 Gate 的等效确认。

当前阶段判定为 `STRICT_STABILITY_VALIDATION_COMPLETE_OWNER_ACCEPTED_GPT_REVIEW`。该项目口径不表示人类专利专业人员已审核，也不构成新颖性、创造性、授权、侵权或其它法律意见。

## 最小修复与证据

- 3 个业务 Case 的真实 Run 均使用真实 Qwen/CNIPA、无 Fixture/best-effort，并完成自动 Gate、Claim Validation、Manifest Hash 和 DOCX 检查；
- 两个 REWORK Case 的修订 Run 为 `20260720122906-9c6dd159-rework`、`20260720122906-98cb63a9-rework`，新 Qwen/CNIPA 调用均为 `0/0`；
- 两个修订 Run 分别完成 4 Claims、2 Claims，Claim Validation 均为 0 Issue，13 项 Manifest Hash 一致，DOCX CRC/打开通过；
- 两个修订 Run 的阶段总耗时约 `1.002s`、`0.996s`；
- Agent 预审与独立 GPT 复核分别覆盖 `4/4`、`5/5` feature，整体 Verdict 为 `PASS`、阻断数 0；
- 独立 GPT 原文 SHA-256 为 `17875f3685e113e47730265be2e5b276e67c5d755518174d65bdf067a1e52749`，并显式记录 `legal_opinion_provided=false`；
- 项目所有者接受该独立 GPT 结果作为项目 Gate 等效确认；
- 离线门禁：112/112 测试、compileall、Repository verifier、`git diff --check` 通过。

## 阶段边界

- 自动 Gate 仍不覆盖完整 Claim–Evidence 语义支撑；本次项目级放行来自可追溯的独立复核和所有者接受记录；
- 不得把项目所有者接受 GPT 复核表述为人类专利专业人员审核；
- 实际专利申请前仍需专业人员审核专利语言、保护范围和法律风险；
- 本阶段不继续叠加 Prompt，不建设自动语义裁决、RAG 或复杂质量平台；
- 按项目所有者要求，不构建交付 ZIP；当前开发分支通过 GitHub 推送交付。

完整矩阵见 [`STRICT_STABILITY_MATRIX.md`](STRICT_STABILITY_MATRIX.md)。

---

# PATENT_DRAFTING_AGENT_STRICT_REAL_VALIDATION_QUALITY_GATE_RECALIBRATION_2026_07_20

## 结论

质量门禁已从“首次 JSON 形态完全一致”调整为“可无损格式差异做审计式规范化，事实、支撑、依赖和安全问题继续失败关闭”。同一脱敏 Case 的真实 `strict` Run `20260720100907-c62283c1` 已完整通过，最终状态为 `completed_with_warnings`，阶段判定为 `STRICT_REAL_VALIDATION_PASS_WITH_WARNINGS`。

本阶段没有增加模式、依赖、外部能力、服务、模型修复轮次或平台组件。Fixture、未知专利号/链接、无来源定量事实、法律结论、候选区别特征遗漏、依赖不存在/循环和必要特征遗漏仍为硬阻断。

## 真实 Run 证据

- 输入快照：`c62283c132d802fb4392fc90f420bc9627a763d678ddb5621d04ac7344c816f9`；
- Run：`20260720100907-c62283c1`；`workflow_mode=strict`；`best_effort.used=false`；
- Qwen：真实调用，`passed`；CNIPA：真实 vendored 工具，`complete_zero_results`；Fixture 未授权、未使用；
- 初次执行在 `generate_disclosure_sections` 因 `technical_problem` 和 `beneficial_effects` 返回非空字符串数组停止；修复后恢复同一 Run，未重复 CNIPA、差异分析或预览；
- 两个数组分别含 3 项和 5 项，确定性合并为段落文本；字段名、规则和元素数写入 `section_recovery.input_normalizations`；
- Claim Plan：1 个方法独立项规划；Claims：1 项独立方法、3 项从属方法；
- Claim Validation：0 Issue、3 条 `dependent_adds_feature` 人工核对 Warning；这些从属项细化已有高层 feature_id，不再因内部分类粒度直接阻断；
- Quality Gate：通过；Claims 未重建；交底书未执行缺字段恢复；
- Manifest：11 个 Artifact Hash 独立复算全部一致；
- DOCX：生成成功，ZIP CRC 通过，`python-docx` 可打开；自动视觉 QA 仍为 `not_run`；
- Run 内无 `.env`、`.key` 或 `.pem`，仓库 `.env` 未跟踪。

## 门禁调整

- Claim Plan 的 `recommended_claim_types` 以实际独立项规划为准；差异写入 `artifact_metadata.normalizations` 和 Warning，不静默隐藏；
- Claims 的整数标量 `depends_on` 可无损转换为整数数组并记录；字符串、布尔值、对象等仍拒绝；
- 从属项未新增高层 feature_id 改为 Warning；规划从属特征遗漏、未知 feature_id、依赖错误和空正文仍阻断；
- 结构化交底书只允许“全部为非空字符串的数组”合并为文本；空数组、混合类型、对象、额外字段、Markdown 围栏和解释性前言仍拒绝。

## 离线回归

- compileall：通过；
- 全量测试：110/110 通过；
- Repository verifier：通过；
- `git diff --check`：通过；
- Fake `flow_first` Run：`20260720100838-841ec752`，完整中断/Resume、6 项 Claims、Claim Validation 0 Issue、DOCX 成功；
- Fake `strict` Run：`20260720101417-841ec752`，完整中断/Resume、6 项 Claims、Claim Validation 0 Issue、DOCX 成功；
- 两条 Fake Run 均明确标记 Fixture，不作为真实外部成功证据。

## 阶段边界

- 真实 `strict` 已证明单 Case 可完整运行，但 CNIPA 本次为零结果，不构成完整查新或法律结论；
- 3 条从属项 Warning 仍需专业人员核对其新增限定和保护层次；
- DOCX 自动逐页视觉 QA 未执行；
- 单 Case 通过后才可进入至少 3 个结构不同脱敏 Case 的稳定性确认；不自动启动。

---

# PATENT_DRAFTING_AGENT_V1_0_2_RELEASE_AND_REAL_VALIDATION

## 结论

V1.0.2 已作为公开交付基线发布。默认 `flow_first` 已在 Windows 11 + 原生 CPython 3.13.3 上完成一次真实 Qwen + vendored CNIPA 端到端验收，未授权或使用 Fixture，最终状态为 `completed_with_warnings`。该证据证明真实外部能力和完整编排路径可用，但不等于 `strict` 真实验收通过，也不替代专利专业审核。

该历史阶段状态为 `PUBLIC_V1_0_2_RELEASED_STRICT_REAL_VALIDATION_DEFERRED`；其后续 `strict` 真实验收结果见本文顶部最新阶段记录。

## 验证证据

- 版本：`1.0.2`；Release tag：`v1.0.2`；
- compileall：通过；
- 全量测试：106/106 通过；
- Repository verifier：通过；
- 干净源码包 Delivery verifier：通过；
- Windows `doctor --fake`、Mermaid PNG smoke、Fake 中断/Resume：通过；
- 真实 Run：`20260719115206-841ec752`；
- Qwen：真实 `qwen-plus`，状态 `passed`；
- CNIPA：真实 vendored 工具，聚合 `partial_with_records`；
- 查询结果：3 条成功、2 条零结果、1 条工具错误，去重后 7 条可比较记录；
- Fixture：未授权、未使用；
- Quality Gate：最终通过；发生一次无依据定量值确定性移除；
- Claims：发生一次按 Claim Plan 的确定性重建，最终 5 项、Claim Validation 0 Issue；
- Artifact Manifest Hash：全部复算一致；
- DOCX：CRC 与 `python-docx` 打开检查通过；
- 安全复验：Run 内无 `.env`，API Key 精确泄漏匹配为 0；
- 验收判定：`REAL_FLOW_PASS_WITH_WARNINGS`。

## 保留限制

- 该真实成功证据属于默认 `flow_first`，不是 `strict`；
- CNIPA 存在部分失败，不能升级为完整查新或法律结论；
- Claims 经过一次确定性重建，不满足下一阶段 strict 首次通过 Gate；
- DOCX 未完成自动逐页视觉 QA；
- Windows Python 3.12/3.14、不同字体及 Office/WPS 组合仍待矩阵验收。

---

# PATENT_DRAFTING_AGENT_WINDOWS_COMPATIBILITY_PYTHON_3_13

## 结论

原生 Windows 兼容计划 W1–W3 已实施，W4 已完成 Windows 11 + 原生 CPython 3.13.3 单版本实机验收。当前可以声明该组合已验证，但 Windows Python 3.12/3.14、不同字体及 Office/WPS 组合和完整发布冻结仍待后续矩阵。

实现范围：

- 跨平台 `scripts/bootstrap.py` 和 `scripts/run_demo.py`；
- 原生 PowerShell `bootstrap.ps1`、`run_demo.ps1`，原 Bash 入口改为薄包装；
- 原生 Windows/MinGW 解释器区分以及 `Scripts`/`bin` 虚拟环境布局探测；
- `npm.cmd`、`mmdc.cmd`、Puppeteer Chrome、Playwright Chromium 和 Windows 字体注册表探测；
- npm 阻止 Puppeteer postinstall 时的显式浏览器安装；
- Python 子进程与 PowerShell 控制台 UTF-8；
- 普通用户无 symlink 权限的测试兼容；
- 安装态工作区与干净交付副本验证语义分离。

## 验证证据

- Windows 11；原生 CPython `3.13.3`；Wheel 平台 `win-amd64`；
- Node.js `24.18.0`；npm `11.16.0`；mmdc `11.12.0`；
- PowerShell Bootstrap 完整重放通过；
- Python 锁定安装与 `pip check` 通过；
- `npm ci`、项目本地 Puppeteer Chrome、Playwright Chromium 通过；
- compileall 与项目测试 `100/100 PASS`；
- Repository verifier：PASS；
- 干净源码包 Delivery verifier：PASS；
- `doctor --fake`：PASS；必需依赖和浏览器检查全部通过；
- Mermaid 中文流程图 PNG smoke：PASS；
- 最终 Fake Run：`20260719105432-841ec752`；
- 人工中断：状态码 `10`；
- 跨进程 Resume：PASS；
- 最终状态：`demo_completed_with_fixture`；
- Claims：6 项；Claim Validation：0 Issue；
- Markdown、DOCX 与必需 SHA-256：完整；
- DOCX SHA-256：`7c74c0f6e6a73c3c71377ab3bf9af846cb17398ca549a3c1a6ca5a0e4d611c66`；
- 本阶段未调用真实 Qwen 或真实 CNIPA；Fixture 未冒充真实检索。

## 保留限制

- 配置字体 `Noto Sans CJK SC` 在本机不可用，Windows 注册表探测诚实记录为 `not_available`；Word 字体替代和视觉结果需人工检查；
- LibreOffice 不可用，未执行自动逐页渲染或视觉 QA；
- npm 仍报告 8 个已知上游依赖告警（6 moderate、2 high），未执行 `npm audit fix`；
- 交付包没有 `.git` 元数据，无法按仓库流程创建本地 commit/tag 或从 Git commit 构建正式归档；
- Windows Python 3.12/3.14 尚未验收。

---

# PATENT_DRAFTING_AGENT_FLOW_FIRST

## 结论

已新增两种正式工作流模式并完成离线验证：

- `flow_first` 成为默认模式，使用可审计 best-effort 策略优先形成完整可审阅草案；
- `strict` 保留原失败关闭行为；
- best-effort 不是第三种模式；
- 两种模式都不放宽真实/Fixture、输入快照、敏感信息、无来源事实、未知专利号/链接和法律结论边界。

`flow_first` 已覆盖候选专利点、检索词、真实 CNIPA 全失败、差异分析、预览、结构化交底书、Claim Plan、Claims 和首次 Claim Validation 的降级路径。每次降级写入 Run Warning、`best_effort.events` 和 Manifest 分类。真实 CNIPA 全失败时保持 `real_cnipa/failed` 和空记录，不自动使用 Fixture。

## 验证证据

- Python 3.14.6 compileall：通过；
- 全量测试：91/91 通过；
- Repository verifier：通过；
- Delivery verifier：通过；
- `doctor --fake`：通过并显示默认 `workflow_mode=flow_first`；
- 默认 `flow_first` Fake Run：`20260719095656-841ec752`；
- 显式 `strict` Fake Run：`20260719095706-841ec752`；
- 两个 Run 均在状态码 `10` 人工中断后跨进程 Resume；
- 两个 Run 均完成 6 项方法/系统 Claims、Claim Validation 0 Issue、Markdown、DOCX 和 SHA-256；
- flow_first 故障注入：CNIPA 全失败无 Fixture 继续、全部模型阶段不可用、Claims 模型失败降级、交底书恢复失败降级均通过；
- 未调用新的真实 Qwen 或真实 CNIPA，未修改 vendored Skill，未 push。

## 文档

[`WORKFLOW_MODES.md`](WORKFLOW_MODES.md) 包含两种模式逐项对比、共同硬边界、best-effort 证据字段和 10 项待优化内容。README、Quick Start、Delivery Guide、完整设计说明、开发计划、未来改进、项目状态和变更记录已同步。

---

# PATENT_DRAFTING_AGENT_V1_0_1_DELIVERY_REPACKAGE

## 结论

V1.0 冻结后的缺陷检查确认 2 项 P1 和 3 项 P2。V1.0.1 完成全部修复，并加入原生 Windows 兼容重构方案与可复现交付归档脚本。Windows 方案在该阶段只规划、不实施；未增加业务功能、未修改 vendored Skill、未调用真实 Qwen 或真实 CNIPA、未 push。该阶段当时状态为 `INDEPENDENT_DELIVERY_CANDIDATE_FROZEN`。

## 修复内容

1. Delivery verifier 在无 `.git` 的源码包模式下分别维护可扫描文件和完整目录清单，禁止目录不再因预过滤而漏检；
2. `.env.example` 显式进入文本和密钥形态扫描，空值与安全占位仍允许；
3. `RunStore` 拒绝绝对路径、路径分隔符、`.`、`..`、空值、空字符和解析后越出 `runs_dir` 的符号链接；
4. Doctor 的 Python 检查与 `pyproject.toml` 一致，只接受 `>=3.12,<3.15`；
5. 保留已存在且明确标记的 Fixture 回退行为，CLI、README、QUICK_START 和 Delivery Guide 明确说明：只有显式演示授权时，真实 CNIPA 零结果或失败且无记录才使用 Fixture。
6. 新增 `docs/WINDOWS_COMPATIBILITY_REFACTOR_PLAN.md`，定义原生 Windows 脚本、Doctor、文档、实机矩阵与冻结 Gate；
7. 新增 `scripts/build_delivery.py`，只从干净的当前 Git commit 生成 UTF-8 ZIP 和 SHA-256。

## 验证证据

- `python -m compileall -q patent_agent scripts tests`：通过；
- 全量测试：84/84 通过；
- `scripts/verify_repository.py`：通过；
- `scripts/verify_delivery.py`：14 类检查全部通过；
- `python -m patent_agent doctor --fake`：通过；
- 禁止目录与 `.env.example` 密钥形态漏检的隔离回归：通过；
- Run 路径越界、符号链接逃逸和 Python 版本边界回归：通过；
- 交付 ZIP 中文文件名、内容、模式、CRC 和父路径拒绝回归：通过；
- Fake Run：`20260717165038-841ec752`；
- 人工中断：状态码 `10`；
- 跨进程 Resume：通过；
- 最终状态：`demo_completed_with_fixture`；
- Claims：6 项，Claim Validation 通过且 0 Issue；
- Markdown、DOCX、JSON 与必需 SHA-256：完整。

本阶段在 `1.0.1` 独立本地 commit、ZIP、SHA、解压复验和本地标签处停止。归档 Hash 和最终路径记录在交付汇报中。

---

# PATENT_DRAFTING_AGENT_INDEPENDENT_DELIVERY_FREEZE_V1_0

## 结论

专利撰写 Agent 已完成 V1.0 独立交付候选收敛。核心业务功能未增加或删减；修改范围只涉及版本、锁定依赖、安装隔离、交付校验、中文文档和两个失败关闭测试。该阶段状态冻结为 `INDEPENDENT_DELIVERY_CANDIDATE_FROZEN`。

- 初始 HEAD：`7d26f2c5eab7fc5325fa44d30e991a3839f13621`
- 版本：`1.0.0`
- Python：`>=3.12,<3.15`
- 平台：Apple Silicon macOS 26.4 已验证；Linux 未实机验收
- Python 锁：`requirements.lock`，精确版本与发行包 SHA-256
- Node 锁：`vendor/patent-disclosure-skill/tools/package-lock.json` + `npm ci`
- Vendor：上游 commit 和 MIT License 完整，不需要再次下载
- Delivery verifier：14 类检查全部通过
- 开发环境：Python 3.14.6；77/77 测试通过
- Python 3.12 干净环境：锁定安装、compileall、77/77 测试通过
- Python 3.13 干净交付环境：锁定安装、Node/Chromium 安装、Delivery verifier、77/77 测试通过
- Fake Run：`20260717162404-841ec752`
- 人工中断：状态码 `10`，`waiting_for_patent_point_selection`
- 跨进程 Resume：通过
- Fake 最终状态：`demo_completed_with_fixture`
- 结构化交底书：必要字段完整，`section_recovery.status=not_needed`
- Claim Plan：方法与系统，2 项独立规划
- Claims：6 项方法/系统独立及从属草案
- Claim Validation：通过，0 Issue
- 输出：JSON、Markdown、DOCX 和必需 SHA-256 完整
- 真实 Qwen smoke：`qwen-plus`，结构化 `status=ok`
- 真实 CNIPA smoke：查询“专利文书生成”，`zero_results`，0 条记录，未使用 Fixture

## 交付阻断修复

首次干净安装发现 `npm ci` 会读取用户级 Puppeteer 缓存；当缓存目录残留但可执行文件缺失时安装失败。修复在项目包装层完成：

1. Bootstrap 将 `PUPPETEER_CACHE_DIR` 固定到 vendored tools 下被忽略的 `.puppeteer-cache`；
2. Exporter 在调用 vendored Mermaid/DOCX 工具时使用同一缓存；
3. README、QUICK_START 和 Delivery Guide 给出一致命令。

第二次全新目录安装通过，Fake DOCX 正常生成。未修改 vendored Skill 业务代码。

## 错误场景验收

77 项自动化测试覆盖：

1. 真实模式 `.env`/进程配置缺失时失败关闭；
2. Qwen 401 与响应正文/Key 抑制；
3. Qwen 非法 JSON；
4. 空材料在模型调用前停止；
5. 无效专利点选择；
6. 原 Case 删除后从快照 Resume；
7. CNIPA 全部零结果；
8. CNIPA 部分超时和查询级 Resume；
9. CNIPA 全部故障；
10. Fixture 未授权不回退；
11. 结构化交底书缺字段或空字段；
12. Claims 依赖、顺序、循环等错误；
13. DOCX 必需失败阻断、可选失败 Warning。

## 已知问题与冻结范围

- CNIPA 外部零结果、部分失败或不可用不属于本阶段业务修复；无记录时不形成正式查新结论。
- 交底书和权利要求必须由专业人员审核。
- 该历史冻结阶段尚未实现自动逐页视觉 QA；当前源码已在 Runner 外实现，跨平台视觉
  一致性仍不保证。
- `npm ci` 报告 8 个不阻断当前运行的上游依赖告警（6 moderate、2 high）。按冻结规则只记录，不运行 `npm audit fix`。
- OCR、复杂解析、支撑矩阵、NLI、法律意见、前后端、部署、数据库、多用户、RAG 和多 Agent 仍在未来改进范围。

最终 ZIP 必须从本阶段独立 commit 生成，写入仓库外 `dist/`，校验 SHA-256，并在第二临时目录解压复验。归档和 Hash 属于 commit 后生成物，不进入 Git；最终汇报记录其绝对路径与 Hash。

---

# PATENT_DRAFTING_AGENT_STRUCTURED_DISCLOSURE_OUTPUT_V0_3_5

## 结论

新 Run 的交底书主路径已由自由 Markdown 完全收敛为结构化章节：Qwen 只返回严格 JSON，Pydantic 校验 7 个必要字段和可选附图说明，缺失字段最多定向补全一次，程序确定性渲染固定章节 Markdown，再执行一次基础内容检查并继续 Claim Plan、Claims、Claim Validation 和 Export。新 Run 不调用 Markdown 标题识别、等价标题映射、围栏规范化、章节插入、反向解析或模型全文自检/重写；本阶段不生成 Mermaid。

离线 75 项测试、compileall、repository verifier 和 Fake doctor 全部通过。27 项结构化专门回归覆盖完整/缺失/空/非字符串/额外字段、代码围栏和 Markdown 标题拒绝、精确单次补全、已有字段保护、固定渲染顺序、基础内容检查、Legacy 零调用、历史只读、Claims/Validation/Artifact Hash。Fake 完整 Run `20260717155642-841ec752` 生成 6 项方法/系统 Claims、Markdown、DOCX 和完整 Hash，状态 `demo_completed_with_fixture`，Fixture 证据未冒充真实外部成功。

唯一新真实 Pilot Run `20260717155836-c62283c1` 使用冻结 Case、固定 `PP-002`、真实 Qwen 和真实 vendored CNIPA，未使用 Fixture。7 条查询为 5 条 `zero_results`、2 条 `tool_error`、0 命中，聚合 `partial_no_records`；差异分析进入 `search_incomplete_no_comparable_prior_art` 并携带 4 个来自本方案的 Claim drafting candidates。

结构化交底书首次响应的 8 个字段全部齐全，无需补全；基础内容检查通过且 0 Issue；程序生成的 Markdown 围栏数为 0。Claim Plan 推荐方法和系统并形成 2 项独立规划；生成 4 项方法/系统独立与从属权利要求；Claim Validation 通过且 0 Issue；Markdown 和 DOCX 均成功生成并写入 SHA-256。最终状态 `completed_with_warnings`，Pilot Verdict 更新为 `PILOT_PASS_WITH_ISSUES`，具备进入独立交付包验收阶段的条件。

- 初始基线：`93837c6151450cd0d02a854788392d6c20e70a6e`
- 真实 Run：`20260717155836-c62283c1`
- Qwen：真实调用通过
- CNIPA：真实 vendored 工具；`Q-001/Q-002/Q-004/Q-005/Q-007=zero_results`，`Q-003/Q-006=tool_error`
- Fixture：未授权、未使用
- 检索聚合：`partial_no_records`
- `disclosure_sections.json`：已生成；SHA-256 `c9417a34eedf3248dc6dc07dcfad94af67176df22961f1442b1e44a7682634de`
- 必要字段：完整
- 字段补全：未执行；`section_recovery.status=not_needed`
- Markdown：程序确定性生成；围栏数 0；SHA-256 `f737407862c69aea6175e4fd655b631cb27a0305dc8d84bc8ce17a8ea1a7b90c`
- DOCX：已生成；`docx_generated=true`；`visual_qa_status=not_run`；SHA-256 `80da0036f030702102ce0ce93f4aa85f4ca29b359ae6d36b43040bba2db27052`
- Claim Plan：`method`、`system`；2 项独立规划；SHA-256 `7a927e0c75cb6c89102df231d6f365bea9cae89a8fcac2705c72ad98e197a536`
- Claims：4 项；`independent_method`、`dependent_method`、`independent_system`、`dependent_system`；JSON SHA-256 `dc6f0be560b081f96e7e6a70e9367d716f9311ff138d7f7fbd40bb9632440a20`
- Claim Validation：通过，0 Issue；SHA-256 `bf780ab3738cfe8f47c758278c0e1e23f9a1f6140c01637f92e75bb2b980fb4e`
- 最终状态：`completed_with_warnings`
- Pilot Verdict：`PILOT_PASS_WITH_ISSUES`
- 独立交付包验收：具备进入条件

保留 Issues：CNIPA 两条工具失败且无可比较专利记录；文书和权利要求仍需专利专业人员审核；当前只验证 Markdown 技术材料；DOCX 未执行人工逐页视觉检查。上述事项不改变本阶段结构化核心闭环通过的结论。

历史 Run `20260717145207-c62283c1` 保持只读，没有迁移或重写。其查询、差异分析、失败 Markdown 和补全响应 Hash 与 V0.3.4 证据一致。Legacy Markdown 代码不再作为新 Run 的可执行降级路径。

---

# PATENT_DRAFTING_AGENT_MARKDOWN_STRUCTURE_NORMALIZATION_V0_3_4

## 结论

最小 Markdown 结构规范化已完成：只删除首个非空行上的唯一未闭合 <code>```markdown</code>、<code>```md</code> 或 <code>```</code> 整篇文档外层包装；无围栏和成对围栏保持不变；正文中部、嵌套、交错或 Mermaid/Python/JSON 等不明确围栏返回 `ambiguous_markdown_fence`。原始与规范化文件分开保存，Run 记录两者 Hash、是否改变内容、围栏数量和首围栏行。首次语义检查与补全合并后的再次语义检查共用同一函数，不增加第二次补全。

离线 74 项测试全部通过。显式 Fake 外层未闭合围栏流程只移除外层控制行，随后识别真实缺失 `TECHNICAL_FIELD`，补全恰好 1 次并生成 6 项方法/系统 Claims；Claim Validation、Markdown Export 和 Artifact Hash 通过，状态 `demo_completed_with_fixture`。兼容的已有补全响应可在不调用模型的情况下安全复用。

指定真实 Run `20260717145207-c62283c1` 只恢复一次。其原始交底书不是允许自动删除的首行外层包装，而是在正文第 72 行出现唯一未闭合 `mermaid` 围栏。任务明确禁止猜测修复正文中部和 Mermaid 结构，因此规范化按 `ambiguous_markdown_fence` 安全停止，原稿未改动、未生成规范化文件。没有再次调用 Qwen、CNIPA 或差异分析，没有使用 Fixture，没有重新生成交底书或创建新 Run。

- 初始基线：`e1498204803e9e7ce8ffa08127662085474600af`
- 真实确认 Run：`20260717145207-c62283c1`（复用一次）
- 规范化状态：`failed`
- 结构化错误：`error_type=ambiguous_markdown_fence`；`fence_count=1`；`first_fence_line=72`
- 原始交底书 Hash：`be76a38bce03a53ab3048edf734452e38d682abc4aa0abf4eeb176bd96d209b4`
- 规范化交底书 Hash：不存在（未修改、未写出）
- V0.3.4 Qwen 调用：0
- CNIPA：未重复；原 7 条仍为 5 条 `zero_results`、2 条 `timeout`、0 命中
- Fixture：未授权、未使用
- 检索聚合：`partial_no_records`
- 差异分析：未重复；原 Hash 不变
- 缺失章节：结构失败后未进行新的语义重检；历史证据仍为补全前 3 项、补全后 `BENEFICIAL_EFFECTS` 与 `EMBODIMENTS`
- 有效交底书：未形成
- Claim Plan / Claims / Claim Validation / Export：未运行
- 最终 Run 状态：`failed`
- Pilot Verdict：`PILOT_BLOCKED`
- 独立交付包验收条件：不具备

## 自动化与 Fake 证据

- `.venv/bin/python -m compileall -q patent_agent scripts`：通过
- `.venv/bin/python -m unittest discover -s tests -v`：74 项通过
- `.venv/bin/python scripts/verify_repository.py`：通过
- `.venv/bin/python -m patent_agent doctor --fake`：通过
- 新增 12 项：无围栏、成对外层围栏、三种允许的未闭合外层围栏、中部未闭合、交错围栏、正文逐字节不变、原始/规范化 Hash、脱敏真实结构、Fake 单次补全下游完成、已有响应安全复用、歧义 Resume 上游去重
- Fake 完整流程：规范化 `normalized`；`content_changed=true`；补全调用 1 次；6 项 Claims；Validation 通过；Export 与 Hash 完整；状态 `demo_completed_with_fixture`
- 历史 Run：缺少 `markdown_normalization` 时按 `not_needed` 读取，不迁移

## 真实证据 Hash

- `prior_art/query_results.json`：`f939e23f1e723953081a0e45768975ae18a80bed87d2049f9eba8c6f9e9aa009`（前后不变）
- `prior_art/prior_art.json`：`ec538ba16d75230e30f07d3128870764c2582906d09b22008470d310747173e3`（前后不变）
- `artifacts/difference_analysis.json`：`eebe808136780b81a882a6920df7e9a41fe479b745350e8d4829e1be950d3c8a`（前后不变）
- `artifacts/disclosure_preview.json`：`b4e84ebdeeb34ff7ba71b58e242a7161561772a48a06e55886c3776294fd5684`（前后不变）
- `artifacts/disclosure_invalid.md`：`be76a38bce03a53ab3048edf734452e38d682abc4aa0abf4eeb176bd96d209b4`（前后不变）
- `artifacts/disclosure_section_recovery_raw.json`：`02ca2024861819ecb46497604f9fb63d7f83375f540ce1170e34eb39f8137c85`（前后不变）

真实流程按授权边界停止，不自动删除或闭合 Mermaid，不进行第二次补全，不进入交付冻结阶段。

# 历史结果：PATENT_DRAFTING_AGENT_DISCLOSURE_SECTION_RECOVERY_V0_3_3

## 结论

交底书必要章节的单次定向补全机制已完成：只请求实际缺失字段，严格解析结构化 JSON，拒绝空字段、Markdown 代码围栏和无来源定量事实，按标准顺序确定性合并且不覆盖已有非空章节，再执行一次原语义合同。新增 17 项测试后共 62 项通过；显式 Fake 缺章完整流程成功进入 Claims、Validation 和 Export。

唯一真实确认复用 Run `20260717145207-c62283c1`。真实 Qwen 返回三个所需非空字段，但旧交底书原稿存在未闭合 Markdown 代码围栏；合并后的 `BENEFICIAL_EFFECTS` 和 `EMBODIMENTS` 标题处于围栏语义内，最终仍缺两个必需章节。Run 按 `section_recovery_failed` 停止，没有第二次补全、全文重写、新 Run、CNIPA 重复或 Fixture。

- 初始基线：`b505a6508d934c3da6d3701733de3e37397e6fee`
- 真实确认 Run：`20260717145207-c62283c1`（复用原 Run）
- 输入与选择：冻结 Case，哈希后缀 `c62283c1`，固定 `PP-002`
- 补全调用：真实 Qwen，恰好 1 次
- 补全前缺失：`TECHNICAL_FIELD`、`BENEFICIAL_EFFECTS`、`EMBODIMENTS`
- 模型响应结构：三个请求字段均存在、为非空字符串、无 Markdown 代码围栏
- 实际恢复：`TECHNICAL_FIELD`
- 补全后缺失：`BENEFICIAL_EFFECTS`、`EMBODIMENTS`
- 补全状态：`failed`
- 结构化错误：`stage=recover_disclosure_sections`；`error_type=section_recovery_failed`
- CNIPA：未重复；原 7 条仍为 5 条 `zero_results`、2 条 `timeout`、0 命中
- Fixture：未授权、未使用
- 检索聚合：`partial_no_records`
- 差异分析：未重复；原 Hash 未变化
- 有效交底书：未形成
- Claim Plan / Claims / Claim Validation / Export：未运行
- 最终 Run 状态：`failed`
- Pilot Verdict：`PILOT_BLOCKED`
- 独立交付包冻结条件：不具备

## 自动化与 Fake 证据

- `.venv/bin/python -m compileall -q patent_agent scripts`：通过
- `.venv/bin/python -m unittest discover -s tests -v`：62 项通过
- `.venv/bin/python scripts/verify_repository.py`：通过
- `.venv/bin/python -m patent_agent doctor --fake`：通过
- 显式 Fake 缺章：首次缺 `TECHNICAL_FIELD`；补全调用 1 次；补全状态 `passed`；6 项 `independent_method`、`dependent_method`、`independent_system`、`dependent_system` Claims；Claim Validation 通过；Export 与所需 Hash 完整；状态 `demo_completed_with_fixture`
- 历史 Run：缺少新状态字段时按 `not_needed` 读取，不迁移
- Resume：补全失败后不会重复补全、CNIPA 或差异分析

## 真实证据 Hash

- `prior_art/query_results.json`：`f939e23f1e723953081a0e45768975ae18a80bed87d2049f9eba8c6f9e9aa009`（前后不变）
- `prior_art/prior_art.json`：`ec538ba16d75230e30f07d3128870764c2582906d09b22008470d310747173e3`（前后不变）
- `artifacts/difference_analysis.json`：`eebe808136780b81a882a6920df7e9a41fe479b745350e8d4829e1be950d3c8a`（前后不变）
- `artifacts/disclosure_preview.json`：`b4e84ebdeeb34ff7ba71b58e242a7161561772a48a06e55886c3776294fd5684`（前后不变）
- `artifacts/disclosure_invalid.md`：`be76a38bce03a53ab3048edf734452e38d682abc4aa0abf4eeb176bd96d209b4`
- `artifacts/disclosure_section_recovery_raw.json`：`02ca2024861819ecb46497604f9fb63d7f83375f540ce1170e34eb39f8137c85`（忽略目录内，仅作真实补全证据）
- `run.json`：`7a4115a74750ba61017f9d957b71cc01de49ec78c487ac6ba68405a5f0e9654`
- `phase_result.md`：`25627f504d4085fed750275e95f08d961eb3c7afcc318e811f031b157be50409`

真实流程按任务规定停止，不增加第二种修复机制，不创建新 Run，不进入交付冻结阶段。

# 历史结果：PATENT_DRAFTING_AGENT_PARTIAL_SEARCH_RECOVERY_V0_3_2

## 结论

检索结果逐条持久化、五态聚合和部分失败继续语义已完成。45 项离线测试全部通过；唯一一次真实复跑证明混合 `zero_results`/`timeout` 不再阻断 `search_prior_art`，差异分析和交底书预览均已完成。随后真实 Qwen 交底书缺少 3 个必需语义章节，属于本次检索修复之外的新阻断，因此停止且未恢复、未创建第二个 Run。

- 初始基线：`6e639e3d44e6919d5c8da308d9ec97c40948faa4`
- 真实复跑 Run：`20260717145207-c62283c1`
- 输入：冻结 Case，哈希后缀 `c62283c1`
- 选择：固定 `PP-002`
- Qwen：真实候选、查询规划、差异分析、交底书预览和交底书生成阶段调用均返回；交底书响应未通过语义章节合同
- CNIPA：真实 vendored 工具 7 条查询；5 条 `zero_results`、2 条 `timeout`、0 命中
- Fixture：未授权、未使用
- 检索聚合：`partial_no_records`
- 差异分析：完成；`search_incomplete_no_comparable_prior_art`；4 个目标特征、0 个 comparison、0 个候选区别特征、4 个 Claim drafting candidates
- 交底书预览：完成
- 交底书：未形成有效 Artifact；缺少 `TECHNICAL_FIELD`、`BENEFICIAL_EFFECTS`、`EMBODIMENTS`
- Claim Plan / Claims / Claim Validation / Export：未运行
- 最终 Pilot Verdict：`PILOT_BLOCKED`
- 独立交付包冻结条件：不具备

## 查询级持久化与恢复

`prior_art/query_results.json` 使用原子替换，每完成一条立即更新：

- 稳定 Query ID：`Q-001` 至 `Q-007`
- 字段：`query_id`、`query`、`status`、`result_count`、`records`、`elapsed_seconds`、`error_type`、脱敏 `error_message`、`completed_at`
- 文件级状态：总查询数、已完成数、`in_progress` 或最终聚合状态
- Resume：按 Query ID 和查询文本复用已完成行，只执行未完成项

真实执行中已观察到 `Q-001` 完成后的 `1/7 in_progress` 文件，随后逐条增长到 `7/7 partial_no_records`。

## 五种聚合状态

- `complete_with_records`：全部正常完成且存在记录，正常比较；
- `complete_zero_results`：全部正常完成但无记录，以 Warning 继续；
- `partial_with_records`：存在记录且有外部失败，带检索限制继续比较；
- `partial_no_records`：至少一条正常零结果且有外部失败、无记录，进入 `search_incomplete_no_comparable_prior_art` 并继续；
- `failed`：只有外部失败且无任何正常完成证据，保存证据后停止。

## 自动化与 Fake/Mock 证据

- `.venv/bin/python -m compileall -q patent_agent scripts`：通过
- `.venv/bin/python -m unittest discover -s tests -v`：45 项通过
- `.venv/bin/python scripts/verify_repository.py`：通过
- `.venv/bin/python -m patent_agent doctor --fake`：通过
- Mock `partial_no_records`：中断前已保存零结果和超时，Resume 只执行 1 条未完成查询；最终生成 6 项方法/系统 Claims，Claim Validation 通过并导出，状态 `completed_with_warnings`
- Mock `partial_with_records`：使用已保存记录继续差异分析、Claims、Validation 和导出，状态 `completed_with_warnings`
- Mock `failed`：全部超时/工具/解析错误时保存 3 条证据并停止，不启用 Fixture
- 历史 `run_state_v1` 继续直接读取，不迁移

## 真实查询摘要

| Query ID | 状态 | 命中 | 耗时（秒） |
|---|---:|---:|---:|
| `Q-001` | `zero_results` | 0 | 85.827 |
| `Q-002` | `timeout` | 0 | 128.804 |
| `Q-003` | `zero_results` | 0 | 7.681 |
| `Q-004` | `zero_results` | 0 | 23.382 |
| `Q-005` | `zero_results` | 0 | 7.493 |
| `Q-006` | `zero_results` | 0 | 6.220 |
| `Q-007` | `timeout` | 0 | 141.500 |

## 真实 Run Artifact Hash

- `prior_art/query_results.json`：`f939e23f1e723953081a0e45768975ae18a80bed87d2049f9eba8c6f9e9aa009`
- `prior_art/prior_art.json`：`ec538ba16d75230e30f07d3128870764c2582906d09b22008470d310747173e3`
- `artifacts/difference_analysis.json`：`eebe808136780b81a882a6920df7e9a41fe479b745350e8d4829e1be950d3c8a`
- `artifacts/disclosure_preview.json`：`b4e84ebdeeb34ff7ba71b58e242a7161561772a48a06e55886c3776294fd5684`
- `artifacts/disclosure_invalid.md`：`be76a38bce03a53ab3048edf734452e38d682abc4aa0abf4eeb176bd96d209b4`（忽略目录内，仅作失败证据）
- `phase_result.md`：`60bbced085347f73c2724ed539a0149ff43c991f3caaecb30c4454d940bd8670`

当前停止，不进入交付冻结阶段。

# 历史结果：PATENT_DRAFTING_AGENT_REAL_CASE_BLOCKER_FIX_V0_3_1

## 结论

V0.3 暴露的两个通用阻断已完成最小确定性修复，并通过 40 项离线自动化测试。唯一一次真实复跑使用冻结 Case、真实 Qwen、真实 vendored CNIPA、固定 `PP-002`，未使用 Fixture；该 Run 在 `search_prior_art` 因真实查询聚合状态集合 `{zero_results, timeout}` 停止，未到达差异分析和交底书阶段。

- 初始基线：`a104cac3c443594021af685481b08bf565577429`
- 真实复跑 Run：`20260717143158-c62283c1`
- 输入：冻结 Case，哈希后缀 `c62283c1`
- Qwen：真实调用成功完成候选专利点和查询规划
- CNIPA：真实工具调用 7 条查询；聚合状态 `zero_results`、`timeout`
- Fixture：未授权、未使用
- 停止阶段：`search_prior_art`
- 恢复/重跑：未进行；任务只允许 Qwen 长文超时时同 Run 恢复一次
- 最终 Pilot Verdict：`PILOT_BLOCKED`

## 两个原阻断的关闭状态

1. **零可比较记录错误结论**：代码与离线回归关闭。新语义为 `no_comparable_prior_art`，比较与候选区别特征为空，Claim Plan 基于本方案核心技术手段继续，最终为 `completed_with_warnings`。
2. **交底书语义 Markdown 合同误拒绝**：代码与脱敏 Fixture 回归关闭。必要章节按语义枚举识别，章节必须非空；附图说明可选；真正缺失时输出结构化缺失章节。

真实复跑因更早的 CNIPA 外部阻断未能对这两条修复做在线端到端确认。

## 自动化与 Fake 证据

- `python -m compileall -q patent_agent scripts`（通过；实际使用 `.venv/bin/python`）
- `python -m unittest discover -s tests -v`：40 项通过
- `python scripts/verify_repository.py`：通过
- `python -m patent_agent doctor --fake`：通过
- Fake/模拟真实全零结果：`comparisons=[]`；无披露状态；无候选区别特征；Claim Plan、6 项方法/系统 Claims、Claim Validation 和导出继续；最终 `completed_with_warnings`
- Resume：完成后不会重复 CNIPA
- 语义合同：标准标题、中文编号、阿拉伯编号、等价标题、末尾冒号、附加章节和脱敏 Pilot Fixture 通过；空/缺技术方案和具体实施方式准确失败

## 新阻断与证据边界

fatal mixed-status 搜索分支在抛出 `SearchError` 前未持久化 `prior_art.json`，只能从 Run 错误确认状态集合为 `timeout, zero_results`，不能可靠给出每条查询的状态。为遵守“唯一一次真实复跑”，本阶段没有再次调用 CNIPA，也没有修改搜索重试、查询规划、召回或证据持久化逻辑。

当前不具备进入独立交付包冻结阶段的条件。阶段在此停止。

# PATENT_DRAFTING_AGENT_REAL_CASE_PILOT_V0_3

## 结论

匿名 Case `QC-LINEAGE-PILOT-001` 已使用真实 `qwen-plus` 和真实 CNIPA 执行。Pilot Verdict 为 `PILOT_BLOCKED`。

- Run ID：`20260717130922-c62283c1`
- Markdown：完整读取；有效字符 `5659`；`SUFFICIENT_FOR_THIS_PILOT`
- 来源：16 个文件，包括 6 份文档、8 个代码文件、2 个自动化测试文件
- 候选专利点：4；自动选择 `PP-002`
- CNIPA：7 条查询，全部 `zero_results`，0 条可比较记录
- Fixture：未授权、未使用
- 差异分析：生成 4 个目标特征、0 个 comparison、4 个候选区别特征；因零记录下仍出现“现有技术未披露”表述，人工观察结论 `REJECT`
- 交底书：一次 Qwen 传输超时后，同 Run 恢复返回的内容未通过语义 Markdown 合同；没有发布交底书 Artifact，结论 `REJECT`
- Claim Plan、Claims、Claim Validation、最终 Markdown/DOCX/JSON Export：未运行
- Pilot 观察包：`runs/20260717130922-c62283c1/pilot_review/`
- 脱敏总结：`docs/pilots/QUALITY_CENTER_REAL_CASE_PILOT_V0_3_SUMMARY.md`

本阶段只为阻断零结果合法流程的通用缺陷增加最小修复和回归测试：真实全零结果可以 Warning 继续；无记录时差异分析忽略公开号占位；搜索 Warning 在后续自检阶段保持。没有为本案例修改 Prompt、材料、查询或候选，也没有创建第二个 Run。

当前停止，不进入后续阶段。

# 历史结果：PATENT_DRAFTING_AGENT_CORE_WORKFLOW_COMPLETION_V0_2

## 结论

阶段 2 已在阶段 1 提交 `4d77d57f7622585bea798ede741b5f71f80b4907` 之上补齐现有技术差异分析、Claim Plan、权利要求草案和最低限度确定性检查。程序入口和人工选择/跨进程恢复接口不变；未修改 vendored Skill、历史提交、真实 `.env` 或历史 Run。

当前输出属于 AI 辅助草案，需由专利专业人员审核，不提供新颖性、创造性、授权、侵权、FTO 或其它法律意见。阶段 3 真实脱敏材料 Pilot 尚未开始。

## 完整流程

```text
读取并快照技术材料
→ Qwen 生成候选专利点
→ PATENT_POINT_SELECTION 人工中断
→ 跨进程恢复
→ 生成查询并执行 CNIPA/Fixture 检索
→ analyze_prior_art_differences
→ generate_disclosure_preview
→ generate_disclosure
→ build_claim_plan
→ draft_claims
→ validate_claims
→ disclosure self_check
→ Markdown / DOCX / JSON 导出与 SHA-256
```

## 差异分析

`difference_analysis_v1` 包含：

- `analysis_scope`：选中专利点、`search_mode`、Fixture 状态和边界说明；
- `target_features`：稳定 `TF-*`、特征文本和材料来源摘要；
- `comparisons`：特征、公开号、标题、`disclosed | partially_disclosed | not_found | uncertain`、分析和建议 Claim Role；
- `candidate_distinguishing_features`：候选区别特征、原因和独立/从属建议；
- `limitations`：zero-result、Fixture、未知公开号清理等限制。

模型生成但未出现在当前检索记录中的公开号会被移除并写入限制。Fixture 必须显示“该分析仅用于演示 Agent 流程，不构成真实现有技术检索结论”。任何“现有技术不存在”、新颖性、创造性、必然授权等结论会被拒绝。

## Claim Plan、Claims 与基础检查

`claim_plan_v1` 包含 Artifact 元数据、标题、推荐类型、独立权利要求必要特征、从属特征组、排除/背景特征和 Warning。候选区别特征必须进入独立或从属规划。

`claims_v1` 包含 Artifact 元数据和 `claim_id`、连续编号、类型、依赖、正文、`feature_ids`。`claims.md` 由 JSON 确定性生成，专业审核说明位于前言，不进入编号正文。

`claim_validation_v1` 检查：

1. 编号从 1 连续递增且不重复；
2. 至少一项独立权利要求，且独立项不依赖其他项；
3. 从属引用存在、指向在先编号且不存在循环；
4. 每项正文非空；
5. 每项从属权利要求至少增加一个新的 `feature_id`；
6. Claim Plan 的独立必要特征和从属特征进入对应类型 Claims；
7. Claim 类型和 `feature_id` 均来自 Claim Plan；
8. 正文不含公开号、Fixture 标识或检索链接；
9. 正文不含法律结论；
10. 正文不含无来源的实测定量结果。

失败会生成 `claim_validation.json`，Run 保持 `failed`，不会标记成功。

## 恢复与兼容

- 每个新阶段完成后写入 Run 状态和对应 Artifact。
- 恢复时已完成的差异分析和 Claim Plan 不会重复调用 Qwen。
- 阶段 1 `run_state_v1` 可直接读取；不迁移、不改写历史 Run。
- 输入快照与 SHA-256 机制继续生效。

## 自动化与 Harness

- 项目自动化测试：`36` 项通过。
- 新增覆盖：Fixture 标记；zero-result/法律结论边界；未知公开号清理；区别特征进入 Claim Plan；不机械生成类型；方法/系统 Claims；编号、依赖、循环、空文本、新增特征、公开号、未知特征、法律结论、无来源百分比；新 Artifact Hash；新阶段恢复去重；旧 Run 读取。
- `python -m compileall -q patent_agent scripts`：通过。
- `python scripts/verify_repository.py`：通过。
- `python -m patent_agent doctor --fake`：通过。

## Fake 完整流程证据

- Run ID：`20260717125339-841ec752`
- `run` 退出码：`10`，按设计等待人工选择
- Provider：Fake deterministic model
- CNIPA：未执行真实查询；使用固定 Fixture
- Search mode：`fake`
- 最终状态：`demo_completed_with_fixture`
- 目标技术特征：`5`
- 候选区别技术特征：`4`
- Claim Plan：`method`、`system`；独立规划 `2`
- Claims：`6` 项，包括独立方法、从属方法、独立系统、从属系统
- Claim Validation：通过，`0` issue
- Disclosure self-check：通过，`1` 轮
- Disclosure Markdown/DOCX：均生成
- DOCX 字体：`Noto Sans CJK SC` 当前不可用
- DOCX render/visual QA：`not_run`

## Artifact 路径和 SHA-256

Run 根目录：`runs/20260717125339-841ec752/`

- `artifacts/difference_analysis.json`：`e4bcc6a5aae4c034773260336a8fb17c558279696df289def6ab0e4622b0a63f`
- `artifacts/disclosure_preview.json`：`352eae2a6e324d7395a6d74e105f1d863c74ef55469967aa9938b4e1fbfae63f`
- `artifacts/claim_plan.json`：`9cb625fb4b0e11f5dba8010d26141af8e9df2701d7c043e6cb80710bf84a7797`
- `artifacts/claims.json`：`4d8e3f05066b6f5622d407e56a7bdefdb3645e96d3a7ffbaa4ba5532814e5fe9`
- `artifacts/claims.md`：`c889eec0f9d957372855e38c4b8f9ccc9a777c9ee43c5dd054cf39905e31b818`
- `artifacts/claim_validation.json`：`43c347843ee90d81e7a4facd00750135c58d8afc897d83fae954c44acc44d7f0`
- `artifacts/一种基于冷热度预测与写放大约束的分层缓存自适应迁移方法及系统_20260717125339.md`：`2d4c34dcb102e4d54ba0dfc53f6ccfa67a92b8774308c5955567b63d067cc11f`
- `artifacts/一种基于冷热度预测与写放大约束的分层缓存自适应迁移方法及系统_20260717125339.docx`：`e060818ad4e1607ff71f0637daab07ba63653da0f018e5182b82a9f76de4a171`

## 真实外部 Demo

仓库执行时没有 `.env` 或 `config.yaml`，不存在可用真实 Qwen 配置，因此未执行真实 Qwen Demo。CNIPA 也未执行真实查询，真实命中为“未验证”，不是零结果或成功。没有把 Fixture 成功报告为真实外部成功。

## 已知限制与下一 Gate

- Claims DOCX 未生成；V0.2 保证 JSON 和 Markdown。
- 未实现 Claim Element–Evidence 支撑矩阵、深层先行基础/充分公开、保护范围最优性、多轮宽窄方案或专业最终稿。
- 未进入真实脱敏材料 Pilot；Fake/Fixture Demo 不代表真实查新或法律质量。
- 复杂/扫描 PDF、OCR、Office 图表/SmartArt 仍未覆盖。
- Disclosure DOCX 未进行渲染或人工逐页视觉 QA。

工程流程已具备进入阶段 3 真实脱敏材料 Pilot 的基础条件，但实际进入仍需后续明确授权、真实脱敏材料、可用 Qwen 配置和真实 CNIPA 边界确认。本阶段在此停止。
