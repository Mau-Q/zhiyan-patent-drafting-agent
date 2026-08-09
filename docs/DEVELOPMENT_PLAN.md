# 开发计划

> **文档职责**：本文件记录已经采用的阶段路线及其演进，不是 live backlog，也不
> 自动授权进入下一阶段。当前状态见[项目状态](PROJECT_STATUS.md)，当前未完成事项
> 见[未来改进](FUTURE_IMPROVEMENTS.md#只保留未完成事项)。

## 阶段 0：仓库与 Harness Bootstrap

建立独立 Git 根目录、忽略规则、项目约束、状态/计划/变更记录、第三方来源固定和仓库自检。

## 阶段 1：独立运行基线

固定参考 Skill；实现 Qwen、CNIPA、文档解析 Adapter；实现文件状态 Runner、`PATENT_POINT_SELECTION` 中断、CLI、Fake 全路径、真实外部 smoke、Markdown/DOCX 导出和基础防失真检查。阶段 1 已由提交 `4d77d57f7622585bea798ede741b5f71f80b4907` 封存。

## 阶段 2：核心业务流程补全

在虚构 Demo 上加入现有技术差异分析、权利要求规划、权利要求 JSON/Markdown 草案和最低限度确定性检查。保持 Fixture/真实检索语义分离，不提供正式法律意见，不进入真实材料 Pilot。本阶段已实现并通过验证，由本阶段独立提交封存。

## 阶段 3：真实脱敏材料 Pilot

仅在后续明确授权、提供真实脱敏材料并具备可用 Qwen/CNIPA 条件后运行。验证材料事实忠实度、真实检索记录差异分析、Claim Plan 适配性和专业人员审阅反馈；不得把模型输出直接作为最终申请文件。

## 阶段 4：权利要求支撑和可靠性

根据 Pilot 反馈决定是否建立 Claim Element–Evidence 支撑矩阵、术语/引用/范围一致性检查、深层先行基础和可追溯修复建议。NLI、充分公开判断和法律质量评估需单独授权和风险设计。

## 阶段 5：独立交付包验收

验证新环境安装、离线/真实能力边界、文档质量、安全性、许可证、可恢复运行、完整 Demo 和交付包独立性。

阶段 5 已完成：V1.0 固定 Python/Node 依赖，新增中文独立交付指南、Delivery verifier、Bootstrap 和一键 Fake Demo；Python 3.12/3.13/3.14 验证通过；干净 Python 3.13 环境完成安装、人工中断、跨进程 Resume、Fixture Demo、结构化交底书、Claims、Validation、DOCX 与 Hash；真实 Qwen/CNIPA smoke 已执行并诚实记录。

原 `v1.0.0` 已完成 commit、归档、SHA、解压复验和本地标签。后续只读检查发现的交付门禁、Run 路径、Python 诊断和帮助语义缺陷已纳入 `1.0.1`，并增加原生 Windows 兼容重构方案和跨平台归档脚本。`1.0.1` 当时在重新执行测试、Fake Demo、归档、SHA 和解压复验后冻结；当前源码树随后经明确授权实施 Windows 兼容，不改变历史冻结证据。

## 阶段 6：flow_first 完整流程优先

经明确授权，在 V1.0.1 冻结基线之上新增默认 `flow_first` 和可选 `strict`。`flow_first` 使用可审计 best-effort 策略处理非安全性的外部失败和结构合同失败；`strict` 保留原失败关闭行为。两种模式都不放宽真实/Fixture 边界、输入快照、敏感信息、无来源事实和法律结论检查。

本阶段以全量离线回归、strict 兼容回归、flow_first 故障注入、完整 Fake 中断/Resume Demo、双 verifier 和独立本地 commit 为完成 Gate，不调用新的真实 Qwen/CNIPA。

## 阶段 7：原生 Windows 兼容实施

W1–W3 已完成：跨平台 Python 安装/Demo 编排、PowerShell 薄入口、Doctor/字体/Node/浏览器探测、UTF-8 子进程边界和中文 Windows 文档均已实施。W4 已在 Windows 11 + 原生 CPython 3.13.3 上完成单版本验收：初始 100 项测试和 V1.0.2 最终 106/106 回归、PowerShell Bootstrap、Repository verifier、干净源码包 Delivery verifier、Doctor、Mermaid PNG smoke、Fake 状态码 `10` 中断、跨进程 Resume、Claims/Validation、Markdown/DOCX 和 Hash 全部通过。

后续 Gate 只剩 Windows Python 3.12/3.14、不同字体与 Office/WPS 组合的跨平台视觉一致性，以及完成完整矩阵后的新版本交付归档。Runner 外的自动逐页视觉 QA 已在当前 macOS 渲染链实现。V1.0.2 已有 commit、tag 和公开 Release，但只承载 Windows Python 3.13 的实机证据；未完成剩余 Gate 前，不扩大为整个 Windows Python 合同的正式支持。

## 阶段 8：V1.1.0 strict 质量提升与真实验收（已完成）

V1.0.2 继续作为公开冻结基线。阶段 8 的质量改进已于 2026-07-20 合并到 GitHub `main`，本地 `main` 已同步；本次不创建新 Tag、GitHub Release 或 ZIP。阶段 8 先保证流程完整，没有建设新的质量评测平台或同时实现深层语义检查、自动视觉 QA 和平台矩阵。复用现有 112 项测试、Fake/Fixture、Run 状态和 Manifest 作为 Harness，当前未完成优先级见 [`FUTURE_IMPROVEMENTS.md`](FUTURE_IMPROVEMENTS.md#当前后续优先级)。

本阶段已重放现有 Fake `flow_first` 和 Fake `strict` 完整路径，并完成 3 个结构不同脱敏 Case 的真实 `strict` 覆盖。两个 REWORK Case 通过零外部调用修订复验、Agent 预审和独立 GPT 复核；项目所有者接受独立 GPT 结果作为项目 Gate 等效确认，最终项目级结论为 `3/3 PASS`。

V1.1.0 的完整流程 Gate 已满足：`flow_first` 回归无退化、正式验收 Run 均未使用 best-effort 或 Fixture、Claims 无确定性重建、Claim Validation 为 0 Issue、Artifact/Manifest Hash 有效且 DOCX 可打开。轻量 Claim–Evidence 审核包、无外部调用修订复验、项目级 `3/3` 稳定性确认和 Runner 外逐页视觉 QA 均已完成；自动语义裁决、深层专业质量优化和完整跨平台矩阵继续后置。

## 阶段 9：审核闭环与修订效率（已合并 `main`）

新增 `prepare-revision`：校验已完成 Run 的 Manifest 后，在被忽略的
`outputs/revisions/` 生成可编辑交底书、Claim Plan、Claims、集中问题摘要、
Claim–Evidence 定位表、工作区 Hash 和完整 `revalidate` 命令。

新增 `record-review`：严格绑定最终 Run 的输入与 Claims Hash，要求全部 feature
恰好覆盖并校验 PASS/REWORK 一致性，在 `outputs/reviews/` 生成独立审核记录和
文件 Hash；不修改原 Run，不验证审核者专业身份，也不提供法律意见。已复现的执行
顺序与路径语义问题进入脱敏 Fixture 回归，全量自动化增至 118 项。

## 阶段 10：章节材料定位与 Claims 专业质量门禁（开发分支完成）

四个核心交底书章节新增 `disclosure_evidence_review.json/.md`，记录稳定段落 ID、
源文件 Hash、解析文本行号、候选摘录和词面匹配分数。该 Artifact 只缩短人工定位
时间，不自动判断章节是否获得材料支撑。

`claim_validation_v2` 新增高置信度失败关闭：正文显式编号必须与 `claim_number`
一致，引用编号必须与 `depends_on` 一致，保护主题必须与 `claim_type` 一致，
从属项必须写出可识别的新增限定。正文没有重复编号时由渲染器按元数据补齐。含混
用语、可能不清楚的“该…”在先基础和低词面对应只形成 Warning，避免把启发式检查
冒充专业法律判断。新 Run、Resume、无外部调用 `revalidate`、修订工作区和 Manifest
均已接入，全量自动化增至 121 项。

## 阶段 11：CNIPA 检索召回率种子基准（开发分支完成）

新增 `benchmark-cnipa` 本地 CLI、3 个公开主题和 5 件已知相关专利的种子集，
计算每条查询 Top-K 并集上的 Case Recall、Macro/Micro Recall、查询预算、耗时和
外部完成状态。Fixture 只验证合同，真实报告独立保存并带输入 Hash。

2026-07-20 完成 baseline、同义词、上下位概念和特征组合真实对照。当前种子集上
baseline 的 Macro/Micro Recall@3 为 `0.50/0.40`；没有扩展策略同时改善召回和
耗时，因此不修改正式 Runner 查询规划。分类号辅助因当前 vendored 工具没有字段
检索入口、返回合同也无 IPC/CPC，明确记录为暂不可测，不伪造增益。全量自动化增至
127 项，详细证据见 [`CNIPA_RECALL_BENCHMARK.md`](CNIPA_RECALL_BENCHMARK.md)。
