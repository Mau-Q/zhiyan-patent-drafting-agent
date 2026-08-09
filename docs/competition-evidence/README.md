# Patent Agent 竞赛技术证据

These documents package existing validated capabilities for competition
presentation, technical review, evaluation, and integration handoff.

They are not roadmap or implementation authority and do not reopen active
feature development.

## 1. Agent technical positioning

Patent Agent 是本地文件状态驱动的专利撰写 Agent：固定输入 snapshot，等待 Human
选择专利点，通过 OpenAI-compatible Qwen adapter 与 vendored CNIPA 路径生成可审阅
草案，并保留 Run/Resume、Manifest、Claim–Evidence、修订/复验 lineage 与真实/Fake/
Fixture 分类。当前状态仍只由 [`docs/PROJECT_STATUS.md`](../PROJECT_STATUS.md) 路由；
本目录不是路线图、当前阶段或法律结论权威。

## 2. Three representative cases

- [材料到 Claim Traceability](case-01-material-claim-traceability.md)：
  `immutable material → Human selection → Claim Plan → Claims → material locator → review boundary`。
- [真实 CNIPA 到有界差异分析](case-02-cnipa-difference-analysis.md)：保留 query-level
  状态、实际 records 和有界比较；`CNIPA_GENERALIZATION = HOLD`。
- [REWORK → Revision → Revalidation Lineage](case-03-revision-revalidation-lineage.md)：
  parent/child、相同输入、证据复用、变更 Hash 与新外部调用数共同构成受控修订证据。

## 3. What differentiates the Agent from direct generic-LLM prompting

工程差异在于不可变输入、Human scope gate、逐查询外部状态、结构化 Claim Plan/Claims、
材料候选 locator、Manifest Hash 和 parent/child revalidation lineage，而不是单次 Prompt
生成更长文本。第三个案例是当前最强工程差异案例，但仍不构成法律质量认证。

## 4. Evidence provenance

三个案例沿用已审计的真实 Qwen/CNIPA Run、确定性检查、owner-accepted GPT second view、
本地 Artifact Hash 和跟踪的合同/冻结摘要。本次迁移没有重新调用 Qwen/CNIPA、重新评审
或修改任何 Run、Manifest、benchmark 与 release evidence。

## 5. Evidence availability/private-reference policy

每个案例使用：

- `SHAREABLE_REPOSITORY_REFERENCE`：Git 跟踪的合同、实现入口和脱敏摘要；
- `LOCAL_PRIVATE_REFERENCE`：被忽略的 `runs/`, `outputs/`, `local_cases/` 和材料；
- `FROZEN_REFERENCE_ONLY`：Run ID、Artifact SHA-256、tag/release 身份；
- `PUBLIC_EXTERNAL_REFERENCE`：可公开核对的 publication identity。

不为获得链接而提交私有技术材料、Run 原文、Prompt、模型响应、外部 payload 或敏感
review 内容。接收方缺少本地 Run 时，只能依据安全身份、状态、Hash 和跟踪合同复核。

## 6. What is NOT proven

这些案例不证明完整查新、通用 CNIPA Recall、precision、新颖性、创造性、FTO、法律
有效性或授权概率；`zero_results` 不等于不存在现有技术；自动 Claim Validation 通过、
candidate locator 或 GPT second view 都不等于专利专业人员审核。也未建立相对通用 LLM
的总体质量、速度或成本优势。

## 7. Evaluation document

[Patent Evaluation Contract](../evaluation/PATENT_EVALUATION_CONTRACT.md) 保留 T1–T10
的测量语义。它定义 `HOW TO EVALUATE`；未知阈值仍是
`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`，不声明当前产品 PASS/FAIL。

## 8. Integration handoff

[Patent Agent Handoff](../integration/PATENT_AGENT_HANDOFF.md) 描述当前 CLI、Human
Gate、Run/Resume、Artifact、Manifest、状态、错误与修订关系；不新造 Web/API、数据库
或平台接口。

## 9. Demo technical scenario

[Patent Demo Scenario](../demo/PATENT_DEMO_SCENARIO.md) 只定义值得展示的 Agent-side
技术序列，不负责最终 UI、后端架构、PPT、视频或竞赛行政。

## 10. Current engineering strategy = DO_NOTHING

```text
OPEN_OWNER_ACTIONABLE_CORE_GAPS = NONE
ACTIVE_FEATURE_DEVELOPMENT = STOPPED
CURRENT_STRATEGY = DO_NOTHING
```

A competition/evaluation/integration documentation gap does not by itself
reopen Agent-core engineering.

Runtime work requires new evidence satisfying an existing reopen condition
or explicit Human authorization.
