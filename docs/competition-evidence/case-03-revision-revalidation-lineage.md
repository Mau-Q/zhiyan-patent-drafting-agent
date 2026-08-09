# Patent Case 03：REWORK → Revision → Revalidation Lineage

## 1. Claim being demonstrated

Patent Agent 的修订不是“让 LLM 再写一版”，而是在相同不可变输入和已校验外部证据上
创建 child Run，只替换有界 Artifact，重新执行确定性检查并记录独立复核。

## 2. Why it matters

初稿可能自动 Gate 全部通过却仍含材料外语义强化。受控修订需要同时回答：问题来自哪一
版、输入是否相同、检索是否被偷偷重跑、哪些文件变了、哪些证据被复用、修订后谁复核。

## 3. Input identity

| Field | Parent | Child revision |
|---|---|---|
| Run ID | `20260720113832-9c6dd159` | `20260720122906-9c6dd159-rework` |
| Input SHA-256 | `9c6dd1590785eb832b63775a86970245f56b97a5f94d3fc069d9fa04bcb0bae9` | 相同 |
| Selected PP | `PP-003` | 相同 |
| Search status | `real_cnipa / complete_with_records` | 复用 |
| New Qwen/CNIPA calls | 原始真实 Run | `0 / 0` |

## 4. Workflow / mechanism

```text
real parent Run
→ automatic gates pass
→ material-support review finds semantic strengthening (REWORK)
→ prepare-revision validates parent Manifest
→ bounded edits: disclosure_sections / claim_plan / claims
→ revalidate creates child Run
→ same input snapshot + byte-identical external evidence
→ deterministic gates + Claim–Evidence package + export
→ independent second-view review
```

## 5. Output artifact

父 Run 的问题包括把实际“先校验再写出”写成“写入后校验”，并增加“低成本、防篡改、
纯数据流、完全脱离运行时依赖”等材料外效果。修订后：

- `parent_run_id=20260720113832-9c6dd159`；
- input SHA-256 完全相同；
- queries、query results、prior art、difference analysis、disclosure preview 逐字节复用；
- `disclosure_sections`、`claim_plan`、`claims` 分别记录 parent/revision Hash 且
  `changed=true`；
- new external calls 为 `qwen=0 / cnipa=0`；
- Quality Gate 和 Claim Validation 通过；
- 修订 Run 总阶段耗时约 `1.002s`；
- Agent 预审与独立 GPT 第二视角为 `4/4 feature PASS / 0 blocker`。

项目 owner 接受该 GPT 结果作为项目 Gate 等效确认，但它不是专业人员审核或法律意见。

## 6. Evidence / locator

```text
runs/20260720113832-9c6dd159/run.json
runs/20260720122906-9c6dd159-rework/run.json
runs/20260720122906-9c6dd159-rework/artifacts/manifest.json
runs/20260720122906-9c6dd159-rework/artifacts/claim_evidence_review.json
local_cases/independent_reviews/gpt_material_support_review_20260720.md
docs/STRICT_STABILITY_MATRIX.md
docs/REVIEW_WORKFLOW.md
```

Run、revision workspace、review 原文位于忽略/私有边界；对外只应使用脱敏流程图、
Run ID、Hash、状态和问题类型。

## 7. Validation provenance

```text
REAL_EXTERNAL_RUN
DETERMINISTIC
INDEPENDENT_REVIEW
FROZEN_REGRESSION
```

父 Run 是真实 Qwen/CNIPA；child 不调用外部服务。独立复核主体是 GPT，owner 接受其
作为项目 Gate，不得改写为 `human_reviewer` 或 `patent_professional`。

## 8. Reproduction / inspection method

查看父子关系和变更/复用 Hash：

```bash
# From the repository root
jq '{run_id,parent_run_id,input_sha256,input_snapshot,
     external_evidence_reuse,rework_artifacts,claim_validation,
     quality_gate,stage_timings}' \
  runs/20260720122906-9c6dd159-rework/run.json
```

验证五类复用证据逐字节相同：

```bash
for rel in \
  prior_art/queries.json \
  prior_art/query_results.json \
  prior_art/prior_art.json \
  artifacts/difference_analysis.json \
  artifacts/disclosure_preview.json
do
  cmp "runs/20260720113832-9c6dd159/$rel" \
      "runs/20260720122906-9c6dd159-rework/$rel"
done
```

当前用户流程（仅在确有修订工作时执行，不用于本案例重复造证据）：

```bash
python -m patent_agent prepare-revision --run-id <completed_parent_run_id>
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --disclosure-sections <workspace>/disclosure_sections.json \
  --claim-plan <workspace>/claim_plan.json \
  --claims <workspace>/claims.json
```

## 9. Failure boundary

- 父 Manifest、输入 snapshot 或检索证据 Hash 不一致时拒绝复用。
- 更改材料、专利点或 query plan 时不能走 `revalidate`，必须启动新 Run。
- child Run 不得覆盖或改写 parent Run。
- 自动 Gate 通过不替代逐 feature 材料支撑复核。
- GPT second view 不得包装为人类或专利专业人员审核。
- 修订的时间收益只覆盖本次 0 外部调用路径，不是所有场景的性能基准。

## 10. What this proves / does NOT prove

### What this proves

- 父子 Run 有显式 `parent_run_id` 和相同输入 SHA-256；
- 五类外部证据在本机逐字节一致；
- 三类修订 Artifact 有 parent/revision Hash 和 `changed=true`；
- child 新 Qwen/CNIPA 调用为 `0/0`；
- 修订后重新执行确定性检查和独立第二视角复核。

### What this does NOT prove

- 修订草案已获专利专业人员认证或法律批准；
- 自动校验可以发现所有材料外语义；
- 所有修订都能在约 1 秒完成；
- 可在修改输入、专利点或检索范围后继续复用旧证据；
- 初稿自动 Gate 通过就足以发布。

## 11. Relevant paths

```text
runs/20260720113832-9c6dd159/
runs/20260720122906-9c6dd159-rework/
docs/STRICT_STABILITY_MATRIX.md
docs/REVIEW_WORKFLOW.md
patent_agent/review_workflow.py
patent_agent/runner.py
```

## 12. Immutable identity summary

```text
INPUT_SHA256 = 9c6dd1590785eb832b63775a86970245f56b97a5f94d3fc069d9fa04bcb0bae9
PARENT_RUN_JSON_SHA256 = 128d576a1925d0a2f85462a85e76c47095f7c0664d8e617b9074bfec5f295938
CHILD_RUN_JSON_SHA256 = 78661019907fbc91eda8e04a62baa733e35bf7a5dcf9d4240bcc2130089c7280
PARENT_CLAIMS_SHA256 = cbaa88589c816f231e42f559405068c2cb7f15d047af340c39eef6b6906f3b3d
CHILD_CLAIMS_SHA256 = 5af5cc41c44380771651ee3dcba3223e137192eb7bfe2167ebe2955b0f5011f9
CHILD_CLAIM_EVIDENCE_SHA256 = b4adfb2881b4eeb173a8b5ac338adc89a9237245077537cce30b4ac942e4f47f
INDEPENDENT_REVIEW_ARCHIVE_SHA256 = 17875f3685e113e47730265be2e5b276e67c5d755518174d65bdf067a1e52749
```

## Evidence provenance

本次包装已重算父子输入 snapshot、全部主要 Artifact Hash，并用 `cmp` 验证五类复用
证据逐字节相同；未执行 Qwen/CNIPA、未重新评审，也未修改任何 Run。

## Evidence availability

| Classification | Reference | Availability boundary |
|---|---|---|
| `SHAREABLE_REPOSITORY_REFERENCE` | `docs/STRICT_STABILITY_MATRIX.md`, `docs/REVIEW_WORKFLOW.md`, `patent_agent/review_workflow.py` | 跟踪的修订、复验与稳定性合同 |
| `LOCAL_PRIVATE_REFERENCE` | parent/child `runs/`、`local_cases/independent_reviews/` 与 revision workspace | 私有/忽略证据，不得为可点击性提交 |
| `FROZEN_REFERENCE_ONLY` | parent/child Run ID、复用/变更 SHA-256、Git tag `v1.0.2` | portable fallback；可核对 lineage，不等于重新评审 |
| `PUBLIC_EXTERNAL_REFERENCE` | 无需公开外部原文 | 对外只使用脱敏流程图、状态、Hash 和问题类型 |
