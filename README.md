# 专利撰写 Agent 1.0.2

专利撰写 Agent 是一个可独立运行的本地 CLI，用于生成中文专利技术交底书和权利要求草案。它不依赖 Claude Code、Cursor、Codex、ChatGPT 对话上下文、Web 服务、数据库，也不需要安装后再次下载参考 Skill。

项目固定复用 `patent-disclosure-skill` 的上游提交 `e4bcb12d02490e8b44e5c9c7cd574644dd70da41`。项目自己的 Runner、Adapter、状态、安全检查和 CLI 均位于 vendor 目录之外。

默认工作流模式为 `flow_first`：在事实真实性和安全边界不放宽的前提下，优先生成带问题清单的完整草案。需要失败关闭验收时使用 `--workflow-mode strict`。两种模式的逐项对比和 best-effort 待优化项见[工作流模式说明](docs/WORKFLOW_MODES.md)。

## 核心流程

```text
材料解析与输入快照
→ Qwen 候选专利点
→ 人工选择中断
→ 跨进程恢复
→ CNIPA 查询级持久化
→ 现有技术差异分析
→ DisclosureSections JSON
→ 程序确定性生成 Markdown / DOCX 交底书
→ Claim Plan
→ 独立及从属权利要求草案
→ Claim Validation
→ JSON / Markdown / DOCX Artifact 与 SHA-256
```

运行状态保存在 `runs/<run_id>/`。新 Run 会快照 Case，并在 `PATENT_POINT_SELECTION` 处以状态码 `10` 暂停。`resume` 只使用不可变输入快照，因此原 Case 被移动或删除后仍可恢复；快照被修改时会拒绝继续。

## 支持的输入

- TXT、Markdown 和部分源代码文本；
- 通过 vendored 转换工具读取 DOCX、PPTX；
- 通过 `pypdf` 读取文本型 PDF。

每个输入都有解析状态和有效字符数。材料为空或总有效内容不足时，在调用 Qwen 前停止。V1.0 不支持扫描 PDF/OCR、复杂 Office 版面保真、图表/SmartArt，也不接入用户现有本地解析服务。

## 环境与安装

Python 范围为 `>=3.12,<3.15`。冻结版已在 Apple Silicon macOS 的 Python 3.12、3.13、3.14 验证；当前源码树另提供原生 Windows PowerShell 安装与 Demo 入口，并在 Windows 11 + 原生 CPython 3.13 上完成兼容验收。尚未完成 Windows 的 Python 3.12/3.14 矩阵，因此不把整个版本范围升级为 Windows 正式支持声明。当前文档导出路径还需要 Node.js、锁定的 Mermaid/Puppeteer 依赖、Puppeteer Chrome 和 Playwright Chromium。LibreOffice 为可选查看/转换工具，不是核心运行依赖。

macOS/Linux：

```bash
./scripts/bootstrap.sh
```

Windows PowerShell：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bootstrap.ps1
```

Bootstrap 将项目安装到仓库内的 `.venv`，但不会修改当前终端。继续执行下文命令前先激活该环境：

```bash
# macOS/Linux
source .venv/bin/activate
```

```powershell
# Windows PowerShell；只调整当前进程的执行策略
Set-ExecutionPolicy -Scope Process Bypass
. .\.venv\Scripts\Activate.ps1
```

如果不希望激活环境，请将下文的 `python` 分别替换为 `.venv/bin/python`（macOS/Linux）或 `& .\.venv\Scripts\python.exe`（PowerShell）。

跨平台 `bootstrap.py` 创建虚拟环境，安装带 Hash 的 Python 锁文件、项目、Node 锁文件、项目本地 Puppeteer Chrome 和 Playwright Chromium。它不会创建或覆盖 `.env`。Windows 入口优先使用 `py -3` 找到原生 CPython，并拒绝使用 MSYS/MinGW Python 冒充标准 Windows 环境，因为后者无法使用锁文件中的标准 Windows Wheel。

## 配置

只有真实 Qwen 模式需要本地密钥：

```bash
cp .env.example .env
cp config.example.yaml config.yaml
```

在被 Git 忽略的 `.env` 中设置 `QWEN_BASE_URL`、`QWEN_MODEL_NAME`、`QWEN_API_KEY`。超时、重试次数、温度、最大 token 和结构化输出模式均可通过配置修改，无需改源码。

程序兼容现有的 `CHUNK_QA_MODEL_BASE_URL`、`CHUNK_QA_MODEL_NAME`、`CHUNK_QA_MODEL_API_KEY`、`CHUNK_QA_MODEL_TIMEOUT`、`CHUNK_QA_MODEL_TEMPERATURE`、`CHUNK_QA_MODEL_RESPONSE_FORMAT`，以及 `DASHSCOPE_API_KEY`。进程环境变量优先于 dotenv 文件。

`config.example.yaml` 展示工作流模式、模型、Run/输出目录、DOCX 是否必需、字体、材料阈值、CNIPA 超时和 Fixture 授权。正式模式默认不允许 Fixture 回退。`workflow.mode` 默认为 `flow_first`，也可设为 `strict`；模式会写入 Run，Resume 沿用原模式。

## CLI

```bash
python -m patent_agent --help
python -m patent_agent doctor --fake
python -m patent_agent doctor --skip-qwen
python -m patent_agent run --fake --case demo_cases/fictional_adaptive_cache
python -m patent_agent run --workflow-mode strict --case local_cases/my_case
python -m patent_agent status --run-id <run_id>
python -m patent_agent resume --run-id <run_id> --response <response_file>
python -m patent_agent revalidate --run-id <run_id> --claims <revised_claims.json>
python -m patent_agent smoke-qwen --env-file <env_file>
python -m patent_agent smoke-cnipa --query "专利文书生成"
```

返回码：

- `0`：成功；
- `10`：等待人工选择；
- `20`：配置、Case 或输入快照错误；
- `21`：Qwen/模型错误；
- `22`：解析或结构化合同错误；
- `23`：阻断性专利检索错误；
- `24`：阻断性基础质量错误；
- `25`：必需 DOCX 导出错误；
- `70`：内部错误。

## 人工选择与 Resume

执行 `run` 后，查看：

```text
runs/<run_id>/interrupts/patent_point_selection_request.json
```

提交且只提交一个候选：

```json
{
  "selected_ids": ["PP-001"],
  "notes": "经人工审阅后选择。"
}
```

随后继续：

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response selection.json
```

Fake Run 会持久化 provider 模式，因此 Resume 不需要额外传入 `--fake`，并且不会访问真实外部服务。

## 修订后的离线重验证

完成后的文书若只需修订结构化交底书、Claim Plan 或 Claims，可创建独立修订 Run：

```bash
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --claims <revised_claims.json>
```

`revalidate` 不修改父 Run，也不调用 Qwen 或 CNIPA。它只复用父 Run 的不可变输入快照、
真实/Fixture 分类和经过一致性及 Hash 校验的检索证据，然后重新执行确定性内容检查、
Claim Validation、Claim–Evidence 审核表和导出。若输入材料、专利点或检索词改变，
必须启动新 Run。

## CNIPA 检索语义

真实 Adapter 包装 vendored CNIPA Patent Gazette 工具。每条查询使用稳定的 `Q-001` 类 ID 独立持久化，状态为 `success`、`zero_results`、`transport_error`、`timeout`、`waf_or_verification_error`、`tool_error` 或 `parse_error`。Resume 会跳过已完成查询。

聚合状态为：

- `complete_with_records`；
- `complete_zero_results`；
- `partial_with_records`；
- `partial_no_records`；
- `failed`。

`strict` 模式下只有聚合 `failed` 阻断流程；默认 `flow_first` 会保存全部真实失败并以无可比较记录继续。`zero_results` 仅表示当前查询没有返回记录。失败、部分失败和零结果都会作为限制进入后续 Artifact，不能被表述为新颖性、创造性、授权、侵权、FTO 或其他法律结论。

Fixture 只用于显式离线 Demo，状态和 Artifact 中会持续标记，绝不属于真实专利检索证据。真实模式不会自动降级到 Fixture；`--allow-cnipa-fixture-fallback` 只能作为显式演示授权，并会在真实 CNIPA 零结果或失败且没有记录时使用带标记的 Fixture。

## 交底书、权利要求与输出

`disclosure_sections.json` 是交底书主业务合同。Qwen 返回标题、技术领域、背景技术、技术问题、技术方案、有益效果、具体实施方式和可选附图说明。必要字段缺失时最多定向补全一次，并且不会覆盖已有非空字段。

程序确定性生成 `disclosure.md`，再派生 `disclosure.docx`。DOCX 文件生成、配置字体可用性、渲染检查和人工视觉 QA 是彼此独立的状态。不同平台可能发生字体替代。

Claim Plan 先于权利要求草案。Claim Validation 检查编号、依赖存在性和顺序、循环依赖、空文本、从属项新增特征、规划类型与特征覆盖、公开号/链接、法律结论和无来源定量结果。输出仍是 AI 辅助草案，必须由专利专业人员审核。

`runs/<run_id>/artifacts/` 下的核心文件：

```text
difference_analysis.json
disclosure_sections.json
disclosure.md
disclosure.docx（生成成功时）
claim_plan.json
claims.json
claims.md
claim_validation.json
claim_evidence_review.json
claim_evidence_review.md
manifest.json
```

`manifest.json` 记录 Artifact SHA-256、真实/Fixture 分类以及修订 Run 的外部证据复用血缘。
新 Run 的 `run.json.stage_timings` 记录阶段尝试、开始/完成时间和耗时。
Claim–Evidence 的候选摘录和词面匹配分数只用于缩短人工定位时间，不构成自动语义支撑结论。

## 安全边界

- `.env`、API Key、真实 Case、Run、输出、日志、虚拟环境、浏览器缓存和 `node_modules` 均被忽略，并从交付归档中排除。
- Qwen Adapter 不记录鉴权头、完整 Prompt、请求正文、响应正文或完整技术材料。
- CNIPA 只接收短技术查询词，不接收完整 Case。
- Delivery verifier 检查归档内容中的禁止路径、明显密钥、来源记录和核心合同。

## 当前限制

V1.0 不提供自动 Claim–Evidence 语义裁决、OCR、复杂 PDF 版面解析、第二专利检索源、NLI、充分公开判断、授权概率、法律意见、审查意见答复、FTO、多法域撰写、专业最终权利要求、跨平台 DOCX 视觉一致性、前端、Web API、服务部署、数据库、多用户、RAG/向量检索或多 Agent 编排。当前 Claim–Evidence 仅生成带来源定位和 Hash 的人工审核包。Windows 当前只具备 Python 3.13 的实机证据，Python 3.12/3.14 和完整字体/Office 组合仍待矩阵验收。

CNIPA 可能返回零结果、超时或部分失败。没有可比较记录时不能形成正式查新结论。所有交底书和权利要求都需要专业审核。

进一步阅读：[完整设计说明书](docs/PATENT_DRAFTING_AGENT_DESIGN.md)、[快速开始](QUICK_START.md)、[独立交付指南](docs/DELIVERY_GUIDE.md)、[Windows 兼容重构方案](docs/WINDOWS_COMPATIBILITY_REFACTOR_PLAN.md)、[未来改进](docs/FUTURE_IMPROVEMENTS.md)。

## 许可证与来源

项目代码使用 [MIT License](LICENSE)。第三方来源见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)，上游完整 MIT 文本保留在 `vendor/patent-disclosure-skill/LICENSE`。
