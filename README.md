# 专利撰写 Agent

一个可独立运行的本地 CLI：从中文技术材料生成可审阅的技术交底书与权利要求草案，并保留输入快照、检索状态、校验报告和 Artifact SHA-256。支持人工选择中断、跨进程恢复，以及不重新调用 Qwen/CNIPA 的离线修订复验。

> 输出是 AI 辅助草案，不是法律意见，也不能替代专利专业人员审核。

公开 Release 为 [`v1.0.2`](https://github.com/Mau-Q/zhiyan-patent-drafting-agent/releases/tag/v1.0.2)。当前源码已包含发布后的 strict 质量与时间效率改进；既有 Tag 内容保持不变。

## 当前状态

| 项目 | 当前证据 |
|---|---|
| 产品形态 | 本地 Python CLI；无 Web 服务、数据库或多 Agent 平台 |
| 运行模式 | 默认 `flow_first`；验收使用 `strict`；离线流程使用 `--fake` |
| 自动化 | `135/135 PASS`；compileall、Repository verifier 通过 |
| strict 稳定性 | 3 个结构不同脱敏业务 Case，项目级 Gate `3/3 PASS` |
| 修订复验 | 两次 `revalidate` 观测约 `1.002s`、`0.996s`；新 Qwen/CNIPA 调用均为 `0/0` |
| CNIPA 种子基准 | 3 个公开主题、5 件已知相关专利；核心字面词策略真实 Macro/Micro Recall@3 `1.00/1.00` |
| DOCX 质量 | 独立逐页渲染检查已实现；中文字体回退、自动规则与 GPT/人工复核分别留痕 |
| Qwen API | 默认 `qwen3.7-plus`；同 Case A/B 后直接使用，3.7 Run 材料支撑 `5/5 PASS`、DOCX `3/3 PASS` |
| 已验证环境 | Apple Silicon macOS：Python 3.12/3.13/3.14；Windows 11：原生 CPython 3.13 |

其中两个修订 Case 的独立 GPT 逐项复核由项目所有者接受为项目 Gate 的等效确认。该口径不表示人类专利专业人员已审核，也不构成新颖性、创造性、授权、侵权或其它法律意见。证据见[项目状态](docs/PROJECT_STATUS.md)和[strict 稳定性矩阵](docs/STRICT_STABILITY_MATRIX.md)。
Qwen 模型升级的同 Case 质量与耗时证据见[Qwen 3.7 Plus 对比](docs/QWEN37_MODEL_COMPARISON.md)。

## 选择运行模式

| 场景 | 推荐模式 | 行为 |
|---|---|---|
| 日常试跑、优先形成完整可审阅草案 | `flow_first`（默认） | 非安全性问题可形成带 Warning 的 best-effort 草案 |
| 冻结验收、回归测试、质量放行 | `strict` | 结构合同或质量 Gate 未通过即停止 |
| 无网络的安装与全流程验证 | `--fake` | 使用明确标记的 Fake/Fixture，不冒充真实外部成功 |

两种正式模式都不会放宽密钥安全、输入快照、真实/Fixture 分类、材料外事实和法律结论边界。best-effort 是 `flow_first` 的可审计降级结果，不是第三种正式模式。逐阶段差异见[工作流模式说明](docs/WORKFLOW_MODES.md)。

## 最快离线体验

首次 Bootstrap 会安装锁定依赖，并下载 Puppeteer Chrome 与 Playwright Chromium，实际耗时取决于网络。

macOS/Linux：

```bash
./scripts/bootstrap.sh
./scripts/run_demo.sh
```

Windows PowerShell：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bootstrap.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_demo.ps1
```

一键 Demo 会执行本地检查、运行 Fake 工作流、处理状态码 `10` 的人工选择中断、跨进程 Resume，并验证最终分类。预期终态是：

```text
demo_completed_with_fixture
```

这只证明本地完整流程可运行。Fixture 不是真实 CNIPA 结果，不能支持查新、授权或法律结论。逐步命令和故障排查见[快速开始](QUICK_START.md)。

## 工作流

```text
材料解析与输入快照
→ Qwen 候选专利点
→ 人工选择中断
→ 跨进程 Resume
→ CNIPA 查询级持久化
→ 现有技术差异分析
→ DisclosureSections JSON
→ 确定性生成 Markdown / DOCX
→ 交底书核心章节—材料定位
→ Claim Plan
→ 独立及从属权利要求草案
→ Claim Validation v2（结构 + 专业质量门禁）
→ Claim–Evidence 审核包
→ Manifest 与 SHA-256
```

每个新 Run 保存在 `runs/<run_id>/`，并快照 Case 输入。在 `PATENT_POINT_SELECTION` 阶段，CLI 以状态码 `10` 暂停；`resume` 只读取不可变快照，因此原 Case 被移动或删除后仍可恢复，快照被修改时则拒绝继续。

## 运行真实 Case

Python 合同为 `>=3.12,<3.15`。真实 Qwen 模式需要被 Git 忽略的本地配置：

```bash
cp .env.example .env
cp config.example.yaml config.yaml
```

在 `.env` 中设置 `QWEN_BASE_URL`、`QWEN_MODEL_NAME=qwen3.7-plus` 和
`QWEN_API_KEY`，然后：

```bash
python -m patent_agent doctor
python -m patent_agent run \
  --workflow-mode strict \
  --case local_cases/my_case
```

查看保存的选择请求：

```text
runs/<run_id>/interrupts/patent_point_selection_request.json
```

提交且只提交一个候选 ID：

```json
{
  "selected_ids": ["PP-001"],
  "notes": "经审阅后选择。"
}
```

继续运行：

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response local_cases/my_case/selection.json

python -m patent_agent status --run-id <run_id>
python -m patent_agent status --run-id <run_id> --summary
```

首次人工选择必须传 `--response`。如果 Run 已越过人工选择、只是在后续阶段失败，
修复问题后可直接执行 `python -m patent_agent resume --run-id <run_id>`，无需重复提交
选择文件。

正式模式不会自动使用 Fixture。只有显式演示授权才可使用 `--allow-cnipa-fixture-fallback`，而且最终结果仍归类为 Demo。

## 离线修订复验

完成后的文书如果只需修改结构化交底书、Claim Plan 或 Claims，无需重新运行外部模型与检索：

```bash
python -m patent_agent prepare-revision \
  --run-id <completed_parent_run_id>
```

该命令校验父 Manifest 后，在被忽略的 `outputs/revisions/` 中生成三个可编辑
JSON、集中问题摘要、交底书章节/Claim–Evidence 定位表和完整复验命令。

```bash
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --disclosure-sections <revised_disclosure_sections.json> \
  --claim-plan <revised_claim_plan.json> \
  --claims <revised_claims.json>
```

三个修订文件均可选；未提供的 Artifact 从父 Run 复制。`revalidate`：

- 不修改父 Run；
- 不调用 Qwen 或 CNIPA；
- 校验父 Run 输入快照、CNIPA 三份证据和 Manifest Hash；
- 重新执行确定性内容检查、章节材料定位、Claim Validation v2、
  Claim–Evidence 审核包和导出；
- 在新 Manifest 中记录父 Run、复用证据 Hash 和外部调用计数。

如果输入材料、专利点或检索词发生变化，必须启动新 Run，不能复用该路径。

最终草案完成外部逐项复核后，可创建不改写 Run 的独立审核记录：

```bash
python -m patent_agent record-review \
  --run-id <final_run_id> \
  --review <claim_evidence_decision.json>
```

审核记录严格绑定输入与 Claims Hash，并保存审核主体类型、逐 feature 结论和文件
SHA-256。`owner_accepted_gpt`、普通人工和自报专业人员身份保持区分，均不会被
Agent 自动解释为法律意见。完整合同见[修订与外部审核记录](docs/REVIEW_WORKFLOW.md)。

## 输出与审计

| 输出 | 作用 |
|---|---|
| `disclosure_sections.json` | 交底书主业务合同 |
| `disclosure.md` / `disclosure.docx` | 确定性派生的可读文书 |
| `disclosure_evidence_review.json/.md` | 四个核心章节与候选材料位置的人工审核包 |
| `claim_plan.json` | 独立项、从属特征与排除项规划 |
| `claims.json` / `claims.md` | 权利要求草案 |
| `claim_validation.json` | 结构、引用编号、保护主题、从属限定及清楚性提示 |
| `claim_evidence_review.json/.md` | feature、Claim 与候选材料位置的人工审核包 |
| `manifest.json` | Artifact SHA-256、分类与修订血缘 |
| `run.json.stage_timings` | 阶段尝试、起止时间、耗时与结果 |

候选摘录和词面匹配分数只用于缩短定位时间，不构成自动语义支撑结论。`docx_generated=true` 也不等于跨平台逐页视觉 QA 已通过。

## DOCX 逐页视觉 QA

DOCX 生成后可在 Runner 外独立检查，不会重新调用 Qwen 或 CNIPA，也不会改写原 Run：

```bash
python -m patent_agent qa-docx \
  --docx runs/<run_id>/artifacts/disclosure.docx
```

报告和逐页 PNG 默认写入被 Git 忽略的 `outputs/docx_qa/`。自动检查覆盖 DOCX
CRC/打开、PDF 与 PNG 页数、空白页、页边溢出、中文文本保留和中文渲染字体证据。
未传 `--review` 时，`visual_qa_status` 必须保持
`manual_review_required`，不能把规则通过冒充逐页视觉通过。

逐页看完 PNG 后，可传入绑定 DOCX SHA-256、覆盖每一页的
`docx_visual_review_v1` JSON；审核主体只允许 `gpt_visual` 或
`human_visual`。这只确认当前渲染链的版式与可读性，不是专利专业审核，也不形成
新颖性、创造性或法律结论。完整合同和示例见
[DOCX 视觉 QA](docs/DOCX_VISUAL_QA.md)。

## 真实检索与 Fixture 边界

- 真实 Adapter 包装仓库内固定版本的 CNIPA Patent Gazette 工具；
- 查询结果按查询独立持久化，Resume 会跳过已完成查询；
- `zero_results` 只表示当前查询没有返回记录，不表示现有技术不存在；
- 超时、部分失败和零结果都会作为限制写入下游 Artifact；
- 真实模式不会静默降级到 Fixture；
- Fixture 只用于离线 Demo，不能支持新颖性、创造性、授权、侵权或 FTO 结论。

## CNIPA Recall@K 种子基准

仓库包含 3 个公开主题、5 件已知相关专利的可复现种子集。离线命令只验证指标合同：

```bash
python -m patent_agent benchmark-cnipa --fixture --top-k 3
```

真实 baseline 不需要 Qwen 配置，只调用 vendored CNIPA：

```bash
python -m patent_agent benchmark-cnipa \
  --live \
  --strategy baseline \
  --top-k 3
```

2026-07-20 的真实 baseline Macro/Micro Recall@3 为 `0.50/0.40`。逐项分析漏检后，
核心字面词策略以 5 条查询找回全部 5 件已知相关专利，Macro/Micro Recall@3 为
`1.00/1.00`。正式 Runner 只增加保留核心技术名词与操作的 Prompt 规则；因查询预算
与外部响应条件不同，不宣称时间效率提升。Fixture 指标不得表述为真实召回率，真实
部分失败报告也只能作为召回下界。完整方法、报告 Hash 和限制见
[CNIPA 检索召回率种子基准](docs/CNIPA_RECALL_BENCHMARK.md)。

## 质量与验证

当前轻量 Harness 由 135 项测试、Fake/Fixture 路径、不可变 Run 状态、Claim Validation v2、章节/Claim–Evidence 审核包、CNIPA Recall@K 种子基准、独立 DOCX 逐页 QA、Manifest Hash 和 Repository verifier 组成，没有另建复杂评测平台。

```bash
python -m unittest discover -s tests -q
python -m compileall -q patent_agent scripts tests
python scripts/verify_repository.py
```

3 个结构不同的脱敏业务 Case 已完成真实 `strict` 执行覆盖。两个最初为 `REWORK` 的 Case 完成最小文书修订后，通过零外部调用复验：Quality Gate、Claim Validation、13 项 Manifest Hash、DOCX CRC/打开检查均通过。

这些是软件与项目 Gate 证据，不是专利专业审核或法律结论。

## 输入、平台与安全

支持 TXT、Markdown、部分源代码文本、经 vendored 工具转换的 DOCX/PPTX，以及通过 `pypdf` 读取的文本型 PDF。当前不支持扫描 PDF/OCR、复杂 Office 版面保真、图表/SmartArt，也不接入用户现有本地解析服务。

- `.env`、API Key、真实 Case、Run、输出、日志、虚拟环境、浏览器缓存和 `node_modules` 默认不进入 Git；
- Qwen Adapter 不记录鉴权头、完整 Prompt、请求正文、响应正文或完整技术材料；
- CNIPA 只接收短技术查询词，不接收完整 Case；
- Windows 当前只有原生 CPython 3.13 实机证据；Linux 和 Windows Python 3.12/3.14 尚未形成当前源码树矩阵；
- 不提供自动 Claim–Evidence 语义裁决、授权概率、FTO、多法域撰写、前端、Web API、数据库、RAG/向量检索或多 Agent 编排。

## 文档导航

| 文档 | 用途 |
|---|---|
| [快速开始](QUICK_START.md) | 安装、离线 Demo、真实 Case 和常见故障 |
| [工作流模式](docs/WORKFLOW_MODES.md) | `flow_first`、`strict` 与 best-effort 边界 |
| [项目状态](docs/PROJECT_STATUS.md) | 当前阶段、验证证据和冻结决议 |
| [strict 稳定性矩阵](docs/STRICT_STABILITY_MATRIX.md) | 3 Case 执行、修订和材料支撑结论 |
| [CNIPA 召回率种子基准](docs/CNIPA_RECALL_BENCHMARK.md) | 公开已知相关集、Recall@3、真实策略对照和限制 |
| [DOCX 视觉 QA](docs/DOCX_VISUAL_QA.md) | 字体回退、自动逐页检查和 GPT/人工复核合同 |
| [完整设计说明书](docs/PATENT_DRAFTING_AGENT_DESIGN.md) | 架构、状态、合同和 Artifact 设计 |
| [独立交付指南](docs/DELIVERY_GUIDE.md) | 安装、运行、清理和交付验证 |
| [Windows 兼容方案](docs/WINDOWS_COMPATIBILITY_REFACTOR_PLAN.md) | Windows 原生 Python 与工具链边界 |
| [未来改进](docs/FUTURE_IMPROVEMENTS.md) | 已完成路线和明确后置项 |

## 许可证与来源

项目代码使用 [MIT License](LICENSE)。第三方来源见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。固定复用的 `patent-disclosure-skill` 上游提交为 `e4bcb12d02490e8b44e5c9c7cd574644dd70da41`，完整 MIT 文本保留在 `vendor/patent-disclosure-skill/LICENSE`。
