# 专利撰写 Agent

一个本地运行的中文专利撰写 CLI。输入技术材料后，它会协助完成专利点候选、人工
选择、CNIPA 检索、技术交底书和权利要求草案，并为关键输出保留来源定位、运行状态
和 SHA-256。

它适合生成“可继续审核和修改的草案”，不提供新颖性、创造性、授权概率、侵权或
其他法律结论，也不能替代专利专业人员。

公开版本为 [`v1.0.2`](https://github.com/Mau-Q/zhiyan-patent-drafting-agent/releases/tag/v1.0.2)；
`main` 包含发布后的质量改进。

## 它能做什么

- 在本机保存 Case、输入快照、运行状态和全部 Artifact，不建设 Web 服务或数据库；
- 通过 OpenAI-compatible 接口调用 Qwen，生成结构化中文草案；
- 使用仓库内固定版本的 CNIPA 公布公告工具，不静默切换第二检索源；
- 在专利点选择处暂停，等待人工只选一个候选后再继续；
- 输出技术交底书、Claim Plan、权利要求草案、确定性校验和材料定位审核包；
- 支持跨进程恢复，以及不重新调用 Qwen/CNIPA 的离线修订复验；
- 将真实检索、Fake/Fixture、best-effort 和人工待审核状态明确分开。

```text
技术材料
  → Qwen 生成候选专利点
  → 人工选择一个候选
  → CNIPA 检索与差异分析
  → 结构化交底书
  → Claim Plan 与权利要求草案
  → 确定性校验与材料定位
  → Markdown / DOCX / Manifest
```

## 最快体验

需要 Python `>=3.12,<3.15`。首次安装会下载锁定依赖以及流程需要的浏览器组件。

macOS / Linux：

```bash
./scripts/bootstrap.sh
./scripts/run_demo.sh
```

Windows PowerShell：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bootstrap.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_demo.ps1
```

Demo 会自动完成本地检查、Fake 工作流、人工选择中断和跨进程恢复。成功时最终状态为：

```text
demo_completed_with_fixture
```

这只证明本地流程能够完整运行。Demo 使用的是明确标记的 Fixture，不是真实 CNIPA
检索结果，不能用于查新或法律判断。需要逐步执行时参见[快速开始](QUICK_START.md)。

## 运行真实 Case

### 1. 配置 Qwen

```bash
cp .env.example .env
cp config.example.yaml config.yaml
```

只在被 Git 忽略的 `.env` 中填写：

```dotenv
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL_NAME=qwen3.7-plus
QWEN_API_KEY=
```

不要把 `.env`、真实 Case 或运行结果提交到 Git。

### 2. 准备 Case

建议把真实材料放在已被忽略的 `local_cases/`：

```text
local_cases/my_case/
├── case.yaml
└── materials/
    ├── technical_overview.md
    └── supplement.pdf
```

最小 `case.yaml`：

```yaml
title: 一种待撰写的技术方案
language: zh-CN
contact:
  name: 待填写
  phone: 待填写
  email: 待填写
```

当前支持 TXT、Markdown、部分源代码文本、DOCX、PPTX 和文本型 PDF。扫描 PDF、
OCR、复杂图表或需要版面还原的 Office 文件不在当前解析范围内。

### 3. 启动运行

macOS / Linux 激活虚拟环境：

```bash
source .venv/bin/activate
```

Windows PowerShell：

```powershell
. .\.venv\Scripts\Activate.ps1
```

然后从仓库根目录执行：

```bash
python -m patent_agent doctor
python -m patent_agent run --case local_cases/my_case
```

`run` 会在人工选择专利点时以状态码 `10` 正常暂停，并写出：

```text
runs/<run_id>/interrupts/patent_point_selection_request.json
```

从请求中只选择一个候选 ID，创建例如 `local_cases/my_case/selection.json`：

```json
{
  "selected_ids": ["PP-001"],
  "notes": "经审阅后选择该专利点。"
}
```

继续运行并查看摘要：

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response local_cases/my_case/selection.json

python -m patent_agent status --run-id <run_id> --summary
```

首次人工选择必须提供 `--response`。如果选择已经持久化、Run 只是在后续阶段失败，
修复问题后可以直接执行：

```bash
python -m patent_agent resume --run-id <run_id>
```

## 选择运行模式

| 使用场景 | 命令 | 行为 |
|---|---|---|
| 日常生成草案 | `run --case ...` | 默认 `flow_first`；非安全问题可形成带 Warning 的 best-effort 草案 |
| 验收或失败关闭 | `run --workflow-mode strict --case ...` | 结构或质量校验未通过即停止 |
| 完全离线验证 | `run --fake --case ...` | 只使用明确标记的 Fake/Fixture |

两种正式模式都不会放宽密钥安全、输入快照、材料外事实和真实/Fixture 边界。
`flow_first` 的降级会写入 Run、Warning 和 Manifest，不会伪装成无条件成功。详细差异见
[工作流模式](docs/WORKFLOW_MODES.md)。

## 主要输出

每次运行保存在 `runs/<run_id>/`。常用输出位于 `artifacts/`：

| 文件 | 用途 |
|---|---|
| `disclosure_sections.json` | 技术交底书的结构化主合同 |
| `disclosure.md` / `disclosure.docx` | 确定性派生的可读草案 |
| `claim_plan.json` | 独立项、从属特征与排除项规划 |
| `claims.json` / `claims.md` | 权利要求草案 |
| `claim_validation.json` | 编号、引用、保护主题和从属限定等确定性检查 |
| `disclosure_evidence_review.*` | 交底书核心章节的候选材料位置 |
| `claim_evidence_review.*` | Claim feature 与候选材料位置 |
| `manifest.json` | Artifact SHA-256、分类和修订血缘 |

材料摘录和词面匹配只用于帮助人工定位，不代表系统已经判断语义支撑成立。

## 修改草案而不重新调用外部服务

先为已完成 Run 创建修订工作区：

```bash
python -m patent_agent prepare-revision --run-id <completed_run_id>
```

修改工作区中的结构化交底书、Claim Plan 或 Claims 后，按生成的
`REVISION_GUIDE.md` 执行 `revalidate`。该路径会：

- 保留父 Run 不变；
- 校验输入快照、检索证据和 Manifest Hash；
- 不重新调用 Qwen 或 CNIPA；
- 生成独立修订 Run，并重新执行确定性检查、审核包和导出。

如果输入材料、专利点或检索词改变，必须启动新 Run。完整合同见
[修订与外部审核记录](docs/REVIEW_WORKFLOW.md)。

## DOCX 逐页检查

DOCX 生成后可以在 Runner 外独立渲染检查：

```bash
python -m patent_agent qa-docx \
  --docx runs/<run_id>/artifacts/disclosure.docx
```

报告和逐页 PNG 默认写入被忽略的 `outputs/docx_qa/`。自动规则检查文件可打开、
页数、空白页、页边溢出、中文文本保留和字体证据。未实际逐页复核时，状态仍是
`manual_review_required`；规则通过不等于 Word/WPS 或跨平台版式已经通过。

## 必须保留的边界

| 情况 | 正确解释 |
|---|---|
| CNIPA `zero_results` | 当前查询没有返回记录，不表示现有技术不存在 |
| CNIPA 超时或部分失败 | 保留真实限制；不得按完整检索解释 |
| Fake/Fixture 成功 | 只证明离线流程，不是真实外部成功 |
| Claim Validation 通过 | 只证明确定性规则通过，不是专利专业审核 |
| 材料定位有候选摘录 | 便于人工核对，不是自动语义支撑结论 |
| `docx_generated=true` | 文件已生成，不代表逐页视觉或跨平台一致性通过 |

正式模式不会自动使用 Fixture。只有明确的演示运行才允许显式添加
`--allow-cnipa-fixture-fallback`，而且最终结果仍必须保持 Demo 分类。

## 当前验证范围

- 自动化测试：`135/135 PASS`；compileall、Repository verifier 通过；
- 真实 `strict`：3 个结构不同的脱敏业务 Case 完成端到端执行与项目级复核；该结果
  不等于专利专业人员审核；
- CNIPA 种子基准：3 个公开主题、5 件已知相关专利，核心字面词策略在该小样本上
  Macro/Micro Recall@3 为 `1.00/1.00`，不外推为通用召回率；
- 平台：Apple Silicon macOS 的 Python 3.12/3.13/3.14，以及 Windows 11 原生
  CPython 3.13；Linux、Windows Python 3.12/3.14 和 Office/WPS 组合尚未形成矩阵；
- DOCX：当前 macOS + LibreOffice/Poppler 渲染链已有逐页检查证据，不承诺跨平台
  一致性。

详细证据、Hash 和限制统一维护在[项目状态](docs/PROJECT_STATUS.md)，不在 README
重复展开。

## 开发验证

```bash
python -m unittest discover -s tests -q
python -m compileall -q patent_agent scripts tests
python scripts/verify_repository.py
```

## 文档

| 文档 | 什么时候看 |
|---|---|
| [文档与仓库导航](docs/README.md) | 按当前状态、架构、操作、测试、脚本、基准、冻结证据和历史材料定位 |
| [快速开始](QUICK_START.md) | 需要逐步安装、运行和排错 |
| [工作流模式](docs/WORKFLOW_MODES.md) | 选择 `flow_first` 或 `strict` |
| [项目状态](docs/PROJECT_STATUS.md) | 核对当前证据、冻结决议和限制 |
| [修订与审核](docs/REVIEW_WORKFLOW.md) | 离线修订、复验和外部审核记录 |
| [CNIPA 种子基准](docs/CNIPA_RECALL_BENCHMARK.md) | 查看 Recall@3 方法、报告 Hash 和小样本限制 |
| [DOCX 视觉 QA](docs/DOCX_VISUAL_QA.md) | 查看逐页渲染与复核合同 |
| [完整设计说明](docs/PATENT_DRAFTING_AGENT_DESIGN.md) | 查看架构、状态机与 Artifact 合同 |
| [交付指南](docs/DELIVERY_GUIDE.md) | 构建、验证、清理和独立交付 |

## 许可证

项目代码使用 [MIT License](LICENSE)。第三方来源和许可证见
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。仓库固定复用的
`patent-disclosure-skill` 上游提交为
`e4bcb12d02490e8b44e5c9c7cd574644dd70da41`，其 MIT License 保留在
`vendor/patent-disclosure-skill/LICENSE`。
