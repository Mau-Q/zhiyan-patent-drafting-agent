# 快速开始

所有命令都应从仓库根目录执行。冻结版已验证 Apple Silicon macOS 上的 Python 3.12、3.13、3.14；当前源码树另在 Windows 11 + 原生 CPython 3.13 上完成安装与 Fake 全流程兼容验收。Windows 的 Python 3.12/3.14 尚未完成矩阵验证。

## 1. 安装锁定依赖

macOS/Linux：

```bash
./scripts/bootstrap.sh
```

Windows PowerShell：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bootstrap.ps1
```

Bootstrap 将项目安装到 `.venv`，但不会激活当前终端。继续执行下文命令前先激活：

```bash
# macOS/Linux
source .venv/bin/activate
```

```powershell
# Windows PowerShell；只调整当前进程的执行策略
Set-ExecutionPolicy -Scope Process Bypass
. .\.venv\Scripts\Activate.ps1
```

也可以不激活，直接将下文的 `python` 替换为 `.venv/bin/python`（macOS/Linux）或 `& .\.venv\Scripts\python.exe`（PowerShell）。

辅助脚本不会创建或覆盖 `.env`。参考 Skill 已包含在仓库中，不会再次下载。Windows 入口优先选择 `py -3` 注册的原生 CPython；如果 `python` 指向 MSYS/MinGW，脚本会明确拒绝，以免科学计算依赖退回不可复现的源码构建。

## 2. 检查安装

完全离线检查：

```bash
python -m patent_agent doctor --fake
```

检查本地依赖，但明确跳过 Qwen 配置和连通性：

```bash
python -m patent_agent doctor --skip-qwen
```

## 3. 运行离线 Demo

```bash
python -m patent_agent run \
  --fake \
  --case demo_cases/fictional_adaptive_cache
```

该命令会按设计以状态码 `10` 暂停，打印 `run_id`，并写入人工选择请求：

```text
runs/<run_id>/interrupts/patent_point_selection_request.json
```

在新进程中 Resume：

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json
```

确认最终状态：

```bash
python -m patent_agent status --run-id <run_id>
python -m patent_agent status --run-id <run_id> --summary
```

预期状态是 `demo_completed_with_fixture`。这只证明离线流程可运行；Fixture 记录不是真实 CNIPA 结果，不能支持新颖性或法律结论。

完成后的文书若只修改结构化交底书、Claim Plan 或 Claims，可创建不调用外部服务的修订 Run：

```bash
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --claims <revised_claims.json>
```

父 Run 不会被修改。修订 Run 会复用同一输入快照和经过一致性、Hash 校验的检索证据，
重新执行确定性检查、Claim Validation、Claim–Evidence 人工审核包和导出。材料、
专利点或查询词改变时必须启动新 Run。

默认使用 `flow_first`。需要验证原有严格失败关闭行为时：

```bash
python -m patent_agent run \
  --fake \
  --workflow-mode strict \
  --case demo_cases/fictional_adaptive_cache
```

两种模式的阶段差异、硬边界和 best-effort 待优化项见 `docs/WORKFLOW_MODES.md`。

每个新 Run 的 `run.json.stage_timings` 记录阶段耗时；审核时查看
`artifacts/claim_evidence_review.md`。其中候选摘录只用于定位，不能代替人工支撑结论。

也可以一键执行相同流程：

```bash
./scripts/run_demo.sh
```

Windows PowerShell：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_demo.ps1
```

## 4. 配置真实 Qwen

```bash
cp .env.example .env
cp config.example.yaml config.yaml
```

只在被忽略的 `.env` 中填写：

```dotenv
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL_NAME=qwen3.7-plus
QWEN_API_KEY=
```

不要提交 `.env`。程序同时兼容 `CHUNK_QA_MODEL_*` 环境变量。

验证真实结构化输出调用，不会打印密钥：

```bash
python -m patent_agent smoke-qwen --env-file .env
```

检查真实 vendored CNIPA 工具：

```bash
python -m patent_agent smoke-cnipa --query "专利文书生成"
```

`zero_results` 是诚实的成功查询结果，不表示现有技术不存在。

## 5. 运行 CNIPA Recall@K 种子基准

先用 Fixture 验证指标合同；该结果不是真实 CNIPA 召回率：

```bash
python -m patent_agent benchmark-cnipa --fixture --top-k 3
```

执行最小真实 baseline，不需要 Qwen 配置：

```bash
python -m patent_agent benchmark-cnipa \
  --live \
  --strategy baseline \
  --top-k 3
```

完整 JSON 默认写入被 Git 忽略的 `outputs/cnipa_benchmarks/`。结果数量不等于
Recall；`real_partial` 表示至少一条查询未完成，召回值只能视为下界。当前种子
基准、真实对照和报告 Hash 见
[`docs/CNIPA_RECALL_BENCHMARK.md`](docs/CNIPA_RECALL_BENCHMARK.md)。

## 6. 运行真实 Case

在被忽略的 `local_cases/` 中建立 Case，并让 `case.yaml` 指向材料，然后执行：

```bash
python -m patent_agent doctor
python -m patent_agent run --case local_cases/my_case
```

审阅 `runs/<run_id>/interrupts/patent_point_selection_request.json`，建立只包含一个候选 ID 的响应，然后：

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response local_cases/my_case/selection.json
```

首次人工选择必须传 `--response`。如果选择阶段已经完成、Run 在后续阶段失败，
恢复时只需：

```bash
python -m patent_agent resume --run-id <run_id>
```

正式模式不会自动使用 Fixture。除非明确运行演示，不要添加 `--allow-cnipa-fixture-fallback`；显式添加后，真实 CNIPA 零结果或失败且没有记录时会使用带标记的 Fixture，并把最终状态归类为 Demo。

## 7. 查看 Artifact

```bash
python -m patent_agent status --run-id <run_id>
python -m patent_agent status --run-id <run_id> --summary
```

在 `runs/<run_id>/artifacts/manifest.json` 查看 SHA-256。主要输出为
`disclosure_sections.json`、`disclosure.md`、可选 `disclosure.docx`、
`disclosure_evidence_review.json/.md`、`claim_plan.json`、`claims.json`、
`claims.md`、`claim_validation.json` 和 `claim_evidence_review.json/.md`。

`disclosure_evidence_review` 为技术问题、技术方案、有益效果和具体实施方式
提供候选材料段落、解析文本行号和源文件 Hash。`claim_validation_v2` 对引用编号、
保护主题和从属项新增限定执行确定性阻断，对含混用语、在先基础和低词面对应只提示
人工复核；两者都不自动形成材料支撑或法律结论。

交底书和权利要求都是需要专业审核的草案。`docx_generated=true` 不等于跨平台视觉 QA 通过；还需分别查看 `render_check_status` 和 `visual_qa_status`。

## 8. 修订与记录审核

先生成被忽略的可编辑工作区：

```bash
python -m patent_agent prepare-revision --run-id <completed_run_id>
```

编辑工作区后执行其中 `REVISION_GUIDE.md` 生成的 `revalidate` 命令。取得最终
Run 后，可以把逐 feature 外部复核保存成独立、带 Hash 且不修改 Run 的记录：

```bash
python -m patent_agent record-review \
  --run-id <final_run_id> \
  --review <claim_evidence_decision.json>
```

审核 JSON 合同、主体类型和 PASS/REWORK 一致性规则见
[`docs/REVIEW_WORKFLOW.md`](docs/REVIEW_WORKFLOW.md)。

## 常见故障

- Windows 上 `python -m venv` 生成 `.venv/bin`：当前 `python` 很可能来自 MSYS/MinGW；请安装原生 CPython 并使用 `py -3` 或运行 `bootstrap.ps1`。
- PowerShell 阻止 `npm.ps1` 或本地脚本：安装逻辑直接查找 `npm.cmd`；执行仓库入口时可使用上面的进程级 `-ExecutionPolicy Bypass`，无需修改系统永久策略。
- npm 提示 Puppeteer 安装脚本被阻止：`bootstrap.py` 会显式执行锁定 Puppeteer 包的 `install.mjs`，并把浏览器固定到被忽略的项目本地缓存。
- 状态码 `10`：正常的人工选择中断；提交一个候选 ID 后 Resume。
- 缺少配置：离线验收使用 `--fake`，只查本地依赖使用 `--skip-qwen`，真实运行才创建被忽略的 `.env`。
- Qwen `401/403`：修正本地密钥；程序不输出响应正文和密钥。
- Qwen 非法 JSON：`strict` 返回 `21` 或 `22`；默认 `flow_first` 在对应阶段记录 best-effort 并尝试形成最小草案。
- 空材料：补充可读内容；程序不会调用 Qwen。
- 无效选择：必须从保存的请求中选择且只选择一个 ID。
- 原 Case 已删除：Resume 仍使用 Run 内输入快照。
- Fixture 未授权：离线 Demo 使用 `run --fake`；真实模式不会静默降级。
- CNIPA 超时或部分失败：查看查询级状态；允许继续时会保留明确限制。
- 可选 DOCX 失败：JSON/Markdown 可带 Warning 完成；`docx_required: true` 时返回 `25`。

完整安装、返回码、清理和安全说明见 `docs/DELIVERY_GUIDE.md`。
