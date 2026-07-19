# 开发计划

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

后续 Gate 只剩 Windows Python 3.12/3.14、不同字体与 Office/WPS 组合、自动逐页视觉 QA，以及完成完整矩阵后的新版本交付归档。V1.0.2 已有 commit、tag 和公开 Release，但只承载 Windows Python 3.13 的实机证据；未完成剩余 Gate 前，不扩大为整个 Windows Python 合同的正式支持。

## 阶段 8：V1.1.0 strict 质量提升与真实验收

V1.0.2 继续作为公开冻结基线，新开发使用 `codex/strict-real-validation` 分支。先建立可重复质量评测 Harness，再按“材料忠实度与字段来源 → 首次结构通过 → CNIPA 检索与差异覆盖 → Claim Plan/Claims → Claim–Evidence 支撑矩阵 → 多案例专业审阅”的依赖顺序推进。完整优先级、指标定义和阶段 Gate 见 [`FUTURE_IMPROVEMENTS.md`](FUTURE_IMPROVEMENTS.md#下一阶段建议strict-真实验收)。

本阶段先使用 Synthetic/Fake/Fixture 做离线开发和故障覆盖；真实 Qwen/CNIPA 运行必须另行明确授权，并使用 Git 忽略目录中的脱敏 Case。先完成 1 个 `strict` 真实 Run 的全部 Gate，再扩展到至少 3 个结构不同的 Case。不得重复运行后挑选最好结果，不得把 Fixture、零结果、部分失败或自动 Gate 转述为专业法律结论。

V1.1.0 冻结要求 P0/P1 全部达标、`flow_first` 回归无退化、每个正式验收 Run 均未使用 best-effort 或 Fixture、Claims 无确定性重建、Claim Validation 为 0 Issue、支撑矩阵无未解决阻断项、Artifact/Manifest Hash 有效、DOCX 可打开，并完成专业人员审阅记录。DOCX 自动逐页视觉 QA 和完整跨平台矩阵属于 P2，可独立后续实施，不能替代内容质量 Gate。
