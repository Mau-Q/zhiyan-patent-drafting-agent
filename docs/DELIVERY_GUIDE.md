# 独立交付指南

## 交付身份

- 产品：专利撰写 Agent
- 冻结版本：`1.0.2`
- 产品形态：本地 CLI 与文件状态 Agent 工作流
- Python：`>=3.12,<3.15`
- 平台：冻结版支持 Apple Silicon macOS；当前源码树已在 Windows 11 + 原生 CPython 3.13 完成安装、Fake 流程和真实 Qwen/CNIPA 端到端验收，Windows Python 3.12/3.14 尚未完成矩阵
- 外部能力：OpenAI-compatible Qwen、CNIPA Patent Gazette 公开网站

源码包可独立运行，不依赖编辑器 Agent、对话上下文、插件、Codex Runtime、开发者个人绝对路径、Web 服务、数据库，也不需要再次 clone vendored Skill。

Windows 兼容入口为 `scripts/bootstrap.ps1` 和 `scripts/run_demo.ps1`，业务编排分别位于跨平台 Python 脚本中；PowerShell 只做解释器定位和薄包装。

## 交付包结构

```text
AGENTS.md
README.md
QUICK_START.md
LICENSE
THIRD_PARTY_NOTICES.md
pyproject.toml
requirements.lock
.env.example
config.example.yaml
patent_agent/
vendor/patent-disclosure-skill/
demo_cases/
tests/
scripts/
docs/
```

归档排除 `.git`、`.env`、虚拟环境、`node_modules`、Run、真实 Case、输出、日志、缓存、真实 Pilot 材料、真实生成文书和 API Key。

生成交付包：

```bash
python scripts/build_delivery.py
```

有 Git 元数据时，脚本要求工作区干净并从当前 commit 归档。没有 `.git` 的正式源码包会使用明确禁止项过滤源码树。两种路径均执行 ZIP CRC、SHA-256，并在临时目录重新解压运行 Delivery verifier。

## 环境要求

- Python 3.12、3.13 或 3.14；
- Node.js 与 npm；
- 安装依赖和浏览器时可访问网络；
- Playwright Chromium；
- 真实模型调用时由用户提供 Qwen 配置；
- 真实检索时可访问 CNIPA 公开网站。

LibreOffice 和指定 CJK 字体为可选项，不属于核心业务依赖。不同操作系统和 Office 软件的 DOCX 显示可能不同。

Windows 必须使用原生 CPython。MSYS/MinGW Python 虽然可能报告 `sys.platform=win32`，但其 Wheel 平台不是 `win-amd64`，不属于本项目的原生 Windows 验收环境。

## 安装

macOS/Linux：

```bash
./scripts/bootstrap.sh
```

Windows PowerShell：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bootstrap.ps1
```

两个入口都调用 `scripts/bootstrap.py`。脚本遇到错误会返回非零状态；它不会下载参考 Skill，也不会创建或覆盖 `.env`。安装内容包括 Python 锁文件、项目、`npm ci`、显式 Puppeteer Chrome 和 Playwright Chromium。显式 Puppeteer 步骤用于兼容新版 npm 阻止未授权安装脚本的安全策略。

Bootstrap 将项目安装到 `.venv`，但不会激活当前终端。继续执行本指南中的 `python` 命令前先激活：

```bash
# macOS/Linux
source .venv/bin/activate
```

```powershell
# Windows PowerShell；只调整当前进程的执行策略
Set-ExecutionPolicy -Scope Process Bypass
. .\.venv\Scripts\Activate.ps1
```

不激活时，macOS/Linux 应显式使用 `.venv/bin/python`，PowerShell 应使用 `& .\.venv\Scripts\python.exe`。

## 配置

只有真实运行才复制配置样例：

```bash
cp .env.example .env
cp config.example.yaml config.yaml
```

`.env` 必须保持本地且被 Git 忽略。Qwen 配置包括 Base URL、模型名、API Key、超时、重试次数、温度、最大 token 和 `json_object` 结构化输出模式。程序支持原生 `QWEN_*` 变量和文档列出的 `CHUNK_QA_MODEL_*` 兼容变量。

`config.yaml` 控制：

- 工作流模式；默认 `flow_first`，严格验收可设为 `strict`；
- 模型配置；
- CNIPA 工具、超时、查询上限和 Fixture 策略；
- 材料最少有效字符；
- Run 和输出目录；
- DOCX 是否必需及其字体；
- 日志级别。

进程环境变量优先于 dotenv。正式模式默认 `allow_fixture_fallback: false`。

## 离线验收

```bash
python -m patent_agent doctor --fake
python scripts/verify_delivery.py
./scripts/run_demo.sh
```

Windows PowerShell：

```powershell
& .\.venv\Scripts\python.exe -m patent_agent doctor --fake
& .\.venv\Scripts\python.exe scripts\verify_delivery.py
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_demo.ps1
```

Demo 必须依次完成：

1. 解析并快照虚构 Case；
2. 生成候选专利点；
3. 以状态码 `10` 等待人工选择；
4. 在另一进程提交显式选择；
5. 明确标记 CNIPA Fixture；
6. 生成差异分析；
7. 校验 `DisclosureSections`；
8. 生成 Markdown 和 DOCX；
9. 生成 Claim Plan 与 Claims；
10. 通过 Claim Validation；
11. 写入 Artifact SHA-256；
12. 最终状态为 `demo_completed_with_fixture`。

Fixture 成功仅证明离线工作流，不表示真实 CNIPA 成功，也不构成法律结论。

## 真实运行

先做外部能力 Smoke：

```bash
python -m patent_agent smoke-qwen --env-file .env
python -m patent_agent smoke-cnipa --query "专利文书生成"
```

随后运行本地且被忽略的 Case：

```bash
python -m patent_agent doctor
python -m patent_agent run --case local_cases/my_case
```

默认命令使用 `flow_first`。需要任何结构合同失败都立即停止时，增加 `--workflow-mode strict`。完整对比见 [`WORKFLOW_MODES.md`](WORKFLOW_MODES.md)。

查看保存的中断请求，选择且只选择一个候选，然后：

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response local_cases/my_case/selection.json
```

人工中断后，即使原 Case 被移动或删除，Resume 仍使用已保存的输入快照。

Windows 真实外部验收的脱敏证据见 [`REAL_EXTERNAL_VALIDATION.md`](REAL_EXTERNAL_VALIDATION.md)。真实 Run、API Key 和生成文书不进入源码交付包。

## CNIPA Recall@K 种子基准

离线验证指标合同：

```bash
python -m patent_agent benchmark-cnipa --fixture --top-k 3
```

最小真实 baseline：

```bash
python -m patent_agent benchmark-cnipa \
  --live \
  --strategy baseline \
  --top-k 3
```

Fixture 不是真实召回率；真实 `real_partial` 报告也只能作为下界。报告默认写入
被 Git 忽略的 `outputs/cnipa_benchmarks/`，交付源码只包含公开种子集、Fixture
合同和方法文档，不包含实时返回报告。方法和当前证据见
[`CNIPA_RECALL_BENCHMARK.md`](CNIPA_RECALL_BENCHMARK.md)。

## 返回码

| 状态码 | 含义 |
|---:|---|
| 0 | 成功完成 |
| 10 | 等待人工选择专利点 |
| 20 | 配置、Case 或输入快照错误 |
| 21 | Qwen/模型错误 |
| 22 | 解析或结构化输出合同错误 |
| 23 | `strict` 模式下全部专利检索查询失败 |
| 24 | 阻断性基础内容/权利要求质量规则失败 |
| 25 | 必需 DOCX 导出失败 |
| 70 | 内部错误 |
| 130 | 用户中断 |

## 检索语义

每条查询独立持久化。`zero_results` 表示一次查询完成但未返回记录，不表示现有技术不存在。`partial_with_records` 和 `partial_no_records` 可以带明确限制继续。`failed` 表示全部查询失败：`strict` 阻断，默认 `flow_first` 保存真实失败证据并以无可比较记录继续。

CNIPA 可能因超时、WAF/人机验证、网络、解析或上游工具状态而不可用。程序不会静默切换第二 Provider。`flow_first` 继续时仍保持真实失败和空记录，不会自动使用 Fixture。只有显式传入 `--allow-cnipa-fixture-fallback` 的演示运行，才会在真实 CNIPA 零结果或失败且没有记录时使用带标记的 Fixture；这类 Run 必须保持 Demo 分类。

## Artifact

```bash
python -m patent_agent status --run-id <run_id>
python -m patent_agent status --run-id <run_id> --summary
```

`--summary` 只输出状态、下一动作、总耗时、最慢阶段、降级/阻断、审核状态和关键
Artifact。首次人工选择必须提供 `--response`；若选择已经完成、Run 仅在后续阶段
失败，可直接执行 `python -m patent_agent resume --run-id <run_id>`。

`artifacts/manifest.json` 保存必要结构化和派生输出的 SHA-256。`disclosure_sections.json` 是交底书主业务合同，Markdown/DOCX 为派生文件。Claims JSON/Markdown 和 Claim Validation 是草案与确定性检查，不是专业法律批准。

新 Run 同时生成 `artifacts/disclosure_evidence_review.json/.md` 和
`artifacts/claim_evidence_review.json/.md`。前者定位技术问题、技术方案、
有益效果和具体实施方式，后者定位逐 feature Claims。候选材料摘录、稳定段落 ID、
解析文本行号、源文件 Hash 和词面匹配分数用于缩短人工定位时间，不表示系统已经
作出语义支撑判断。正式放行仍要求人工逐项复核。

`claim_validation_v2` 对正文显式编号与 `claim_number`、引用编号与 `depends_on`、
保护主题与 `claim_type`、从属项新增限定执行确定性失败关闭；正文没有重复编号时
由渲染器按元数据补齐。含混用语、在先基础和 feature 词面对应只作为人工复核
Warning，不构成专业批准或法律意见。

完成后的文书修订可使用：

```bash
python -m patent_agent prepare-revision \
  --run-id <completed_parent_run_id>
```

该命令在被忽略的 `outputs/revisions/` 下生成可编辑 JSON、集中问题摘要、
交底书章节/Claim–Evidence 定位表和完整复验命令，并拒绝覆盖已有工作区。

```bash
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --disclosure-sections <revised_disclosure_sections.json> \
  --claim-plan <revised_claim_plan.json> \
  --claims <revised_claims.json>
```

三个修订文件均为可选；未提供的 Artifact 从父 Run 复制。该命令创建新 Run，
不修改父 Run、不调用 Qwen/CNIPA，并在 `manifest.json.external_evidence_reuse`
记录父 Run、输入 Hash、检索 Artifact Hash 和新外部调用计数。输入、专利点或检索词
发生变化时不得使用此路径。

外部逐项审核完成后，可执行：

```bash
python -m patent_agent record-review \
  --run-id <final_run_id> \
  --review <claim_evidence_decision.json>
```

审核记录位于被忽略的 `outputs/reviews/`，绑定 Run、输入、Claims、
Claim–Evidence 与原始审核文件 Hash，但不修改原 Run。审核主体和结论合同见
[`REVIEW_WORKFLOW.md`](REVIEW_WORKFLOW.md)。

## 常见故障

- `.env` 缺失：离线验收使用 `--fake`，只检查本地依赖使用 `--skip-qwen`，真实 Qwen 才创建被忽略的 `.env`。
- Qwen 认证失败：修正本地 Key。Adapter 不打印密钥和响应正文。
- Qwen 非法 JSON：确认 Endpoint 支持 OpenAI-compatible `json_object`。
- 空材料：补充达到配置阈值的可读文本；空输入不会调用 Qwen。
- 无效选择：只能使用保存请求中的一个 `PP-*` ID。
- 原 Case 删除后 Resume：继续使用原 Run ID，不要重建快照。
- CNIPA 零结果：只解释为当前查询无匹配。
- CNIPA 部分超时：查看 `prior_art/query_results.json`，下游输出必须保留限制。
- CNIPA 全部失败：`strict` 以 `23` 停止；默认 `flow_first` 保存真实失败和空记录，以无可比较记录继续并写入 Warning。两种模式都不能把失败描述成零结果检索。
- Fixture 未授权：离线 Demo 使用 `run --fake`；只有明确演示才授权回退。
- 交底书缺字段：查看结构化错误；只允许一次定向补全。
- Claims 依赖错误：查看 `claim_validation.json`；`strict` 失败关闭，`flow_first` 会保存首次报告、重建一次并重新校验。
- 仅修改生成文书：使用 `revalidate`，避免重新调用 Qwen/CNIPA；若父 Run 输入或检索证据与 Hash/Manifest 不一致则拒绝复用。
- Claim–Evidence 待审核：查看 `claim_evidence_review.md`，候选位置不能直接标记为材料支撑通过。
- 可选 DOCX 失败：JSON/Markdown 可带 Warning 完成；配置为必需时以 `25` 停止。
- Mermaid/Chromium 不可用：在 vendored tools 目录执行 `PUPPETEER_CACHE_DIR="$PWD/.puppeteer-cache" npm ci`，再执行 `python -m playwright install chromium`。

验收期间不要运行自动依赖“修复”命令。非阻断安全告警只记录为已知问题，兼容性升级需另行授权。

## 数据安全

- 不要把真实 Case 放入 `demo_cases/`。
- 不要提交 `.env`、`runs/`、`outputs/`、`local_cases/`、日志、生成文书或 API Key。
- 分享 Run 目录前必须做保密审查。
- Model Adapter 不在普通日志中保存完整 Prompt 和正文。
- CNIPA 只接收短查询词，不接收完整技术材料。
- 分享源码前执行 `python scripts/verify_delivery.py`。

## 卸载与清理

只删除本地产生的状态：

```bash
rm -rf runs outputs local_cases
rm -rf .venv
rm -rf vendor/patent-disclosure-skill/tools/node_modules
rm -f .env config.yaml
```

Playwright 浏览器缓存位于用户级目录；只有确认其他项目不使用时才通过 Playwright 自带命令清理。删除解压后的源码目录即可移除产品本身。

## 已知限制

- CNIPA 可能部分失败、超时、触发 WAF/人机验证或返回零结果；
- 没有可比较记录时不能形成正式查新结论；
- 交底书和权利要求必须由专利专业人员审核；
- 不保证 DOCX 跨平台视觉一致性；
- Windows 当前只有原生 CPython 3.13 实机证据，3.12/3.14、不同中文字体与 Office/WPS 组合仍待矩阵验证；
- 未实现 OCR、复杂版面解析、支撑矩阵、NLI、法律意见、FTO、审查意见答复、多法域、前端/Web API、部署、数据库、多用户、RAG 或多 Agent 编排。
