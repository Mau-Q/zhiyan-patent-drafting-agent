# Patent Case 02：真实 CNIPA 到有界差异分析

## 1. Claim being demonstrated

Patent Agent 能执行真实 vendored CNIPA 编排，逐查询保存成功/零结果状态，持久化实际
返回记录，并把差异分析限制在这些记录内。

## 2. Why it matters

“搜索过”不是单一布尔值。平台和评审需要知道每条查询是否成功、是否零结果、返回了
什么、是否启用 Fixture，以及后续分析究竟比较了哪些记录。

## 3. Input identity

| Field | Value |
|---|---|
| Run | `20260720102714-c62283c1` |
| Workflow | `strict` |
| Input snapshot SHA-256 | `c62283c132d802fb4392fc90f420bc9627a763d678ddb5621d04ac7344c816f9` |
| Selected Patent Point | `PP-002` |
| Search mode/status | `real_cnipa / complete_with_records` |
| Fixture fallback | `fixture_fallback_authorized=false` |

## 4. Workflow / mechanism

```text
Human-selected PP-002
→ 7 planned queries
→ 7 query-level results persisted
→ 1 success + 6 zero_results
→ 2 deduplicated records
→ 5 target features
→ 9 feature/record comparisons
→ difference analysis with explicit limitations
```

## 5. Output artifact

查询状态：

- `query_count=7`，`completed_query_count=7`；
- “哈希一致性校验”返回 `success / 2 records`；
- 其余 6 条查询为 `zero_results`；
- 聚合状态 `complete_with_records`。

去重后的实际记录：

- `CN120710805A`；
- `CN120030663A`。

差异分析包含 5 个 target features 和 9 个 feature/record comparisons。通用哈希校验
只被认定为 `partially_disclosed`；Artifact 明确声明分析仅基于当前两条返回记录。

## 6. Evidence / locator

```text
runs/20260720102714-c62283c1/run.json
runs/20260720102714-c62283c1/prior_art/queries.json
runs/20260720102714-c62283c1/prior_art/query_results.json
runs/20260720102714-c62283c1/prior_art/prior_art.json
runs/20260720102714-c62283c1/artifacts/difference_analysis.json
runs/20260720102714-c62283c1/artifacts/manifest.json
docs/CNIPA_RECALL_BENCHMARK.md
```

Run 位于 Git 忽略目录；公共仓库只保存 Adapter/合同、公开种子和受限 benchmark 报告。

## 7. Validation provenance

```text
REAL_EXTERNAL_RUN
DETERMINISTIC
```

`external_checks.qwen=passed`、`external_checks.cnipa=passed`，无 Fixture/best-effort。
本案例证明真实外部编排和 Artifact 真实性，不证明检索总体 Recall。

另有 3 个公开主题/5 件已知相关专利的种子基准，`focused_core_terms` 在该定向种子集
达到 Recall@3 `1.00/1.00`。该策略来自已观察漏检后的定向修复，不是独立 holdout；
`CNIPA_GENERALIZATION=HOLD` 保持不变。

## 8. Reproduction / inspection method

```bash
# From the repository root
.venv/bin/python -m patent_agent status \
  --run-id 20260720102714-c62283c1 --summary

jq '{query_count,completed_query_count,aggregate_status,
     query_results:[.query_results[]|{query,status,result_count:(.records|length)}]}' \
  runs/20260720102714-c62283c1/prior_art/query_results.json

jq '{search_mode,search_status,fixture_fallback_authorized,
     records:[.records[]|{publication_number,title,source_url}]}' \
  runs/20260720102714-c62283c1/prior_art/prior_art.json

jq '{analysis_scope,analysis_status,limitations,
     feature_count:(.target_features|length),
     comparison_count:(.comparisons|length)}' \
  runs/20260720102714-c62283c1/artifacts/difference_analysis.json
```

不要重新执行真实 CNIPA；本案例的复验是对既有 Run 状态、记录和 Hash 的只读检查。

## 9. Failure boundary

- `zero_results` 是查询级真实状态，不等于“没有相关现有技术”。
- 真实查询失败/部分失败必须留在 `query_results.json` 和聚合状态中。
- 正式模式不会静默降级到 Fixture；Fixture 只有显式 Demo 授权才可使用并保持 Demo 分类。
- 差异分析不得超出实际返回 publication records。
- 当前 Adapter/基准不支持完整查新、通用 Recall、precision 或法律结论。

## 10. What this proves / does NOT prove

### What this proves

- 7 条真实 CNIPA 查询均留下 query-level 状态；
- 实际两条返回记录被去重、持久化并进入差异分析；
- real 与 Fixture 路径分离；
- 5 个目标特征与两条记录形成 9 项有界比较；
- 输出保留“仅基于当前返回记录”的限制。

### What this does NOT prove

- 完整现有技术检索或未知相关专利的总体 Recall；
- precision、专业相关性标注或通用 CNIPA 质量；
- 新颖性、创造性、FTO、法律有效性或授权概率；
- 6 条 `zero_results` 说明不存在相关现有技术；
- 小型定向种子集可以外推到所有技术领域。

## 11. Relevant paths

```text
runs/20260720102714-c62283c1/
docs/CNIPA_RECALL_BENCHMARK.md
docs/REAL_EXTERNAL_VALIDATION.md
patent_agent/adapters/cnipa.py
patent_agent/claim_workflow.py
```

## 12. Immutable identity summary

```text
INPUT_SHA256 = c62283c132d802fb4392fc90f420bc9627a763d678ddb5621d04ac7344c816f9
RUN_JSON_SHA256 = 07b0f62c7c71ceb02c49e8958449095bfa6a934f862d42d331925122c5a30f5b
DIFFERENCE_ANALYSIS_SHA256 = 3bba1210bc40aa4c78ed45c1ade47bd651ecea9be39e9c1e71d6dae578d1ffe3
CLAIM_PLAN_SHA256 = f74365da36d5affdd8e472e68c411374eb6e9f5bcde55cf7c2e53037538abcdd
CLAIMS_SHA256 = fd435e9ad51143a721436d3e16096f08954b418c03488f2bdbc8be44c92f9088
```

## Evidence provenance

该 Run 的输入 snapshot 和主要 Artifact Hash 已在本次包装中只读复算一致。记录标题和
公开 publication number 可用于演示；不要复制私有技术材料或原始外部 payload。

## Evidence availability

| Classification | Reference | Availability boundary |
|---|---|---|
| `SHAREABLE_REPOSITORY_REFERENCE` | `docs/CNIPA_RECALL_BENCHMARK.md`, `docs/REAL_EXTERNAL_VALIDATION.md`, Adapter/差异分析实现 | 跟踪的合同、公开种子与受限验证摘要 |
| `LOCAL_PRIVATE_REFERENCE` | `runs/20260720102714-c62283c1/` 与原始外部 payload | 仅本地持有者可查；不得因 Demo 需要提交 |
| `FROZEN_REFERENCE_ONLY` | Run ID、Input/Artifact SHA-256、Git tag `v1.0.2` | portable fallback；证明既有 Run 身份，不证明通用 Recall |
| `PUBLIC_EXTERNAL_REFERENCE` | `CN120710805A`, `CN120030663A` publication identity | 可核对公开 publication metadata；不扩张 difference-analysis 范围 |
