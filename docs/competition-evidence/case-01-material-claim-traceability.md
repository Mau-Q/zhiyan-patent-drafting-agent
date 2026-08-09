# Patent Case 01：材料到 Claim Traceability

## 1. Claim being demonstrated

Patent Agent 将不可变技术材料、Human 选定的专利点、Claim Plan、Claims 和材料候选
位置保存在同一个 Run lineage 中；自动定位只提供复核入口，不冒充材料支撑或法律判断。

## 2. Why it matters

直接生成专利文本容易引入材料外效果、顺序、参数或技术关系。这个案例把“保护特征来自
哪里”变成可检查的 feature/Claim/段落候选关系，并保留人工/专业审核边界。

## 3. Input identity

| Field | Value |
|---|---|
| Run | `20260720165140-c62283c1` |
| Workflow | `strict` |
| Input snapshot SHA-256 | `c62283c132d802fb4392fc90f420bc9627a763d678ddb5621d04ac7344c816f9` |
| Selected Patent Point | `PP-001` |
| Provider/Search | real Qwen / `real_cnipa` |
| Fixture / best-effort | 未使用 / `best_effort.used=false` |

输入目录被 Hash 固定；本案例不复制私有技术材料正文。

## 4. Workflow / mechanism

```text
immutable material snapshot
→ 3–5 Patent Point candidates
→ PATENT_POINT_SELECTION interrupt
→ Human selects PP-001
→ bounded difference analysis
→ structured disclosure
→ Claim Plan (method + system)
→ 12 Claims / 5 feature IDs
→ deterministic Claim Validation
→ Claim–Evidence candidate locators
→ independent review record + Manifest
```

候选专利点生成中的三项 `unsupported_validation_claim` 被
`patent_point_grounding` 清洗并留痕。

## 5. Output artifact

- 12 项 Claims：1 项独立方法 + 5 项从属方法 + 1 项独立系统 + 5 项从属系统；
- `TF-001..TF-005` 进入 Claim Plan/Claims 映射；
- 每个 feature 对应 2–4 个 Claim 编号；
- 每个 feature 保存 3 个材料候选位置；
- 候选位置含稳定 `paragraph_id`、source path、source SHA-256、解析行范围和词面分数；
- 例如 `TF-001` 的首个候选为 `P-4a3f8ddc98e155f5`、源文件
  `materials/technical_description.md`、解析行 51；
- Claim Validation v2：`passed=true`、`issue_count=0`、6 个 advisory；
- `automatic_support_decision=false`，release status 仍为 `human_review_required`。

自动 locator 使用确定性字符 bigram overlap。它的用途是缩短人工查找时间，不是说最高
词面分数就自动支持 Claim。

## 6. Evidence / locator

在仓库根目录下：

```text
runs/20260720165140-c62283c1/run.json
runs/20260720165140-c62283c1/interrupts/patent_point_selection_{request,response}.json
runs/20260720165140-c62283c1/artifacts/claim_plan.json
runs/20260720165140-c62283c1/artifacts/claims.json
runs/20260720165140-c62283c1/artifacts/claim_validation.json
runs/20260720165140-c62283c1/artifacts/claim_evidence_review.json
runs/20260720165140-c62283c1/artifacts/manifest.json
outputs/reviews/20260720165140-c62283c1/review-20260720171153/review_record.json
```

`runs/`、`outputs/` 和材料均为 Git 忽略/本地证据，不应直接公开打包。

## 7. Validation provenance

```text
REAL_EXTERNAL_RUN
DETERMINISTIC
INDEPENDENT_REVIEW
```

独立审核记录的主体为 `owner_accepted_gpt`，5/5 feature 为 `SUPPORTED`，整体
`PASS`；同时明确：

```text
reviewer_identity_verified=false
legal_opinion_provided=false
automatic_support_decision=false
```

因此这是项目 owner 接受的 GPT 第二视角复核，不是专利代理师/专业人员认证。

## 8. Reproduction / inspection method

```bash
# From the repository root
.venv/bin/python -m patent_agent status \
  --run-id 20260720165140-c62283c1 --summary

jq '{run_id,input_sha256,input_snapshot,selected_patent_point_id,
     patent_point_grounding,claim_validation,claims,quality_gate,
     external_checks,search_mode,search_status,best_effort}' \
  runs/20260720165140-c62283c1/run.json

jq '{feature_count,release_status,automatic_support_decision,
     candidate_locator_method,entries:
       [.entries[]|{feature_id,claim_numbers,
        candidate_count:(.candidate_evidence|length)}]}' \
  runs/20260720165140-c62283c1/artifacts/claim_evidence_review.json

jq '{reviewer_type,reviewer_identity_verified,legal_opinion_provided,
     overall_verdict,entries:[.entries[]|{feature_id,verdict}]}' \
  outputs/reviews/20260720165140-c62283c1/review-20260720171153/review_record.json
```

重算输入 snapshot 应调用仓库已有 `hash_case`，不打印材料正文：

```bash
.venv/bin/python - <<'PY'
from pathlib import Path
from patent_agent.utils import hash_case
print(hash_case(Path('runs/20260720165140-c62283c1/inputs')))
PY
```

## 9. Failure boundary

- 首次 `run` 必须在 `PATENT_POINT_SELECTION` 暂停；平台不能替用户自动选点。
- locator 候选是 `candidate_only`，不能自动变成 `SUPPORTED`。
- Claim Validation 只证明已实现的编号、依赖、保护主题、从属新增限定等确定性规则。
- 历史 REWORK 案例证明自动 Gate 0 Issue 仍可能有材料外语义强化。
- CNIPA 在该 Run 为 `complete_zero_results`；不能为专利性提供正面证据。
- DOCX `visual_qa_status=not_run`，不能描述为版式验收通过。

## 10. What this proves / does NOT prove

### What this proves

- 技术材料以不可变输入 SHA-256 进入 Run；
- Human 明确选择 `PP-001`；
- 5 个 feature 与 12 项 Claims/Claim Plan 有可解析关系；
- 每个 feature 有稳定材料候选位置和源文件 Hash；
- 确定性校验、审核主体、审核结论和 Artifact Hash 被记录。

### What this does NOT prove

- 自动 locator 已完成语义支撑判断；
- Claims 已经专利专业人员审核；
- 草案具有新颖性、创造性、FTO 或授权可能性；
- `complete_zero_results` 表示没有现有技术；
- 12 项 Claims 比通用 LLM 草案更优。

## 11. Relevant paths

```text
runs/20260720165140-c62283c1/
outputs/reviews/20260720165140-c62283c1/review-20260720171153/
docs/REVIEW_WORKFLOW.md
docs/PATENT_DRAFTING_AGENT_DESIGN.md
patent_agent/claim_evidence.py
```

## 12. Immutable identity summary

```text
INPUT_SHA256 = c62283c132d802fb4392fc90f420bc9627a763d678ddb5621d04ac7344c816f9
RUN_JSON_SHA256 = f4e5529a0a26fd3984bd692b6cee1917199074360920d5f9a4b4807252851c31
CLAIM_PLAN_SHA256 = 5a14789d968332c216ac4ff6a19b74456267515f84e7886de26a8340d75bf33d
CLAIMS_SHA256 = a23556468937c827a94aa038f011273fbb7dae1bdebf5e158061f89fc12df945
CLAIM_VALIDATION_SHA256 = 0e528fb6640c250bba438210b7a28d9e0688c4d923c7dde42bd72e68971c4dde
CLAIM_EVIDENCE_REVIEW_SHA256 = 2acf9c109c87068c3c2403e541a0a49786dfce4dca0550ee809497b39c119786
REVIEW_RECORD_SHA256 = 60b0301ffe1a7b992ba3763321d2fc61220a03cc7d05537103a3dd234c022e2e
```

## Evidence provenance

输入 snapshot 与 Run 中全部主要 Artifact Hash 已在本次包装中只读复算一致；没有复制
私有材料、Prompt、凭据或外部 payload，也没有新 Qwen/CNIPA 调用。

## Evidence availability

| Classification | Reference | Availability boundary |
|---|---|---|
| `SHAREABLE_REPOSITORY_REFERENCE` | `docs/REVIEW_WORKFLOW.md`, `docs/PATENT_DRAFTING_AGENT_DESIGN.md`, `patent_agent/claim_evidence.py` | 跟踪的流程合同与实现入口，可随仓库复核 |
| `LOCAL_PRIVATE_REFERENCE` | `runs/20260720165140-c62283c1/`, `outputs/reviews/20260720165140-c62283c1/`、原始技术材料 | 含私有/忽略 Artifact；不得为链接完整性提交 |
| `FROZEN_REFERENCE_ONLY` | Run ID、Input/Artifact SHA-256、`docs/STRICT_STABILITY_MATRIX.md`、Git tag `v1.0.2` | portable fallback；只保存安全身份、状态与边界 |
| `PUBLIC_EXTERNAL_REFERENCE` | 无需依赖公开外部原文 | 本案例证明 lineage/locator 工程合同，不公开技术材料 |
