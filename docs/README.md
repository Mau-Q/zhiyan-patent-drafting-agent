# 文档与仓库导航

本页是仓库信息架构的入口。它说明“去哪里找”，不复制各文档的合同正文，也不改变
任何运行、交付或冻结证据路径。若说明与 live checkout 不一致，以 Git 状态、对应
权威文件和实际 verifier 结果为准。

## 权威与生命周期

| 要回答的问题 | 权威入口 | 生命周期说明 |
|---|---|---|
| 当前源码树处于什么状态？ | [项目状态](PROJECT_STATUS.md) | 当前开发状态接口；历史证据只作背景 |
| `v1.0.2` 发布了什么？ | Git `v1.0.2` 标签、[变更记录](CHANGELOG.md)及既有冻结证据 | 发布身份冻结；不得用当前源码结果改写历史结论 |
| 某一开发阶段当时验证了什么？ | [阶段结果](PHASE_RESULT.md)、[pilots/](pilots/)和[checkers/](checkers/) | 追加式历史证据；不是当前状态 |
| 当前还有哪些后续工作？ | [未来改进](FUTURE_IMPROVEMENTS.md#只保留未完成事项) | 只以“未完成事项”表为当前待办；后文版本边界是历史参考 |
| 阶段如何演进？ | [开发计划](DEVELOPMENT_PLAN.md) | 已执行路线与阶段记录；不是 live backlog |
| 基准结果是什么？ | [CNIPA Recall 基准](CNIPA_RECALL_BENCHMARK.md)及 [`benchmarks/`](../benchmarks/) | 报告解释结果，JSON 固定输入/Fixture 合同 |

`PROJECT_STATUS.md` 是唯一的当前项目状态入口。`PHASE_RESULT.md` 不因文件顶部记录了
最近阶段而获得当前状态权威；Git 分支、HEAD 和工作树始终通过 live Git 命令确认。

## 竞赛展示、评价与集成交接

- [Competition Evidence](competition-evidence/README.md)：Patent 所属的三个代表案例、
  证据来源、可用性分类和明确非结论；
- [Evaluation Contract](evaluation/PATENT_EVALUATION_CONTRACT.md)：T1–T10 测量合同；
  未知阈值保持 record-only，直到项目 owner 明确设定；
- [Integration Handoff](integration/PATENT_AGENT_HANDOFF.md)：当前 CLI、Human Gate、
  Run/Resume、Artifact、Manifest 与 revision lineage；
- [Demo Technical Scenario](demo/PATENT_DEMO_SCENARIO.md)：值得呈现的既有 Agent-side
  能力，不是整套产品 Demo 或实现权威。

这些文档只做 presentation/evidence packaging，不替代 `docs/PROJECT_STATUS.md`，不重开
Agent-core engineering，也不会自动成为当前 release Gate。

## 用户与开发操作

| 文档 | 用途 |
|---|---|
| [根 README](../README.md) | 产品能力、最快体验、真实 Case、模式、输出与边界 |
| [快速开始](../QUICK_START.md) | 安装、Fake Demo、真实配置、运行和常见故障 |
| [独立交付指南](DELIVERY_GUIDE.md) | 交付包安装、验收、安全、保留与清理 |
| [工作流模式](WORKFLOW_MODES.md) | `flow_first`/`strict` 语义及不可放宽边界 |
| [审核与修订](REVIEW_WORKFLOW.md) | `prepare-revision`、`revalidate`、`record-review` |
| [DOCX 视觉 QA](DOCX_VISUAL_QA.md) | 渲染、自动规则和逐页人工/GPT 复核的分离合同 |

## 架构与合同

- [设计说明书](PATENT_DRAFTING_AGENT_DESIGN.md)：整体架构、数据对象、状态机、
  Artifact、恢复与安全边界。
- [真实外部验收](REAL_EXTERNAL_VALIDATION.md)：已有真实 Qwen/CNIPA 证据及其限制；
  不作为再次调用外部服务的授权。
- [strict 稳定性矩阵](STRICT_STABILITY_MATRIX.md)：strict 验收口径与保留边界。
- [Windows 兼容方案](WINDOWS_COMPATIBILITY_REFACTOR_PLAN.md)：已实施部分、实机证据和
  尚未完成的平台矩阵。
- [Qwen 3.7 同 Case 对比](QWEN37_MODEL_COMPARISON.md)：冻结输入下的单 Case 对比，
  不外推为跨 Case 质量结论。

## 运行时代码地图

运行时代码保持现有顶层包结构；本轮不以文件长度为由拆分模块。

| 路径 | 主要职责 |
|---|---|
| `patent_agent/cli.py` | CLI 路由、参数与返回码 |
| `patent_agent/runner.py` | 文件状态工作流、Run/Resume、阶段持久化、Manifest 编排 |
| `patent_agent/config.py` | 配置与环境边界 |
| `patent_agent/adapters/` | Qwen、CNIPA、Fake 与材料解析适配器 |
| `patent_agent/disclosure.py` | 结构化交底书合同、恢复、渲染与基础检查 |
| `patent_agent/claim_workflow.py` | 差异分析、Claim Plan/Claims 规范化与确定性校验 |
| `patent_agent/claim_evidence.py` | 交底书及 Claim–Evidence 审核定位 |
| `patent_agent/review_workflow.py` | 修订工作区、零外部调用复验、独立审核记录 |
| `patent_agent/exporter.py` | Markdown/DOCX 导出与字体选择 |
| `patent_agent/docx_qa.py` | Runner 外 DOCX 渲染和视觉 QA 合同 |
| `patent_agent/cnipa_benchmark.py` | CNIPA Recall@K 基准执行与报告 |
| `patent_agent/doctor.py`, `platform_support.py` | 环境诊断与跨平台能力探测 |
| `patent_agent/quality.py`, `errors.py`, `utils.py` | 共享质量规则、错误和确定性工具 |

`runner.py` 较大，但同时承载严格的状态与恢复边界。只有在可证明的内聚责任、稳定
调用边界和聚焦回归都具备时才拆分，不能为目录美观触发 Runner/state/Resume 重设计。

## 脚本与验证入口

| 类别 | 入口 | 证据边界 |
|---|---|---|
| 安装 | `scripts/bootstrap.py`、`.sh`、`.ps1` | 本机安装/诊断，不证明外部服务可用 |
| 离线演示 | `scripts/run_demo.py`、`.sh`、`.ps1` | Fake 模型 + Fixture 检索，不是真实外部成功 |
| 仓库验证 | `scripts/verify_repository.py` | 文件、来源、安全与核心导入合同 |
| 交付构建 | `scripts/build_delivery.py` | 从干净提交构建可复现归档 |
| 交付验证 | `scripts/verify_delivery.py` | 包内容、安全、静态与可选运行检查 |
| 基准 | `python -m patent_agent benchmark-cnipa ...` | Fixture 只验证指标合同；真实模式需要单独授权 |
| 外部能力 smoke | `python -m patent_agent smoke-qwen ...` / `smoke-cnipa ...` | 会接触真实服务时必须显式授权并单独记录 |

常规维护优先使用 `.venv/bin/python` 和离线验证路径。Repository verifier 通过只表示
被检查的工程合同未发现回归，不等于专利内容正确、外部服务成功或法律结论成立。

## 测试导航

测试文件保持稳定的平面命名，便于直接按责任运行：

- 工作流/状态/恢复：`test_runner.py`、`test_disclosure_recovery.py`、
  `test_claim_workflow.py`；
- CLI/配置/平台：`test_cli.py`、`test_config.py`、
  `test_windows_compatibility.py`；
- 外部适配器合同：`test_qwen_adapter.py`、`test_cnipa_adapter.py`；这些测试使用
  mock/Fake，不是实时外部验收；
- 审核与输出：`test_review_workflow.py`、`test_docx_qa.py`、
  `test_markdown_normalization.py`；
- 基准与交付：`test_cnipa_benchmark.py`、`test_build_delivery.py`、
  `test_verify_delivery.py`。

针对改动先运行对应文件；涉及 Runner、导入/状态合同、交付清单或广泛共享逻辑时，
再运行完整离线套件。不要用一次 Fake/Fixture PASS 替代真实行为或独立端到端证据。

## 为什么暂不物理移动

现有文档路径已被 README、设计说明、verifier、交付清单和历史证据引用。当前最清楚、
风险最低的改进是先建立生命周期索引和权威声明。`checkers/`、`pilots/`、冻结报告、
测试、脚本与运行模块均保留原路径，避免制造发布引用、Manifest/证据或开发命令迁移。
