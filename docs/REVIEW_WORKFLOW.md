# 修订与外部审核记录

本流程用于已经完成的 Run。它只处理本地 Artifact，不调用 Qwen 或 CNIPA，
不修改父 Run，也不把 GPT、普通人工或自报的专业人员身份自动升级为法律意见。

## 1. 生成修订工作区

```bash
python -m patent_agent prepare-revision \
  --run-id <completed_run_id>
```

命令先校验父 Run 的 Manifest Hash，再在被 Git 忽略的
`outputs/revisions/` 下创建唯一目录，包含：

- `disclosure_sections.json`
- `claim_plan.json`
- `claims.json`
- `disclosure_evidence_review.json/.md`（新 Run）
- `claim_evidence_review.json/.md`
- `REVISION_GUIDE.md`
- `workspace_manifest.json`

`REVISION_GUIDE.md` 集中列出 Quality Gate、Claim Validation、Run Warning、
交底书章节与 Claim–Evidence 定位数量和完整 `revalidate` 命令。工作区不会覆盖已有目录；
显式 `--output-dir` 时，目标也必须位于配置的 `outputs_dir` 内。

章节定位覆盖技术问题、技术方案、有益效果和具体实施方式。每条候选位置记录稳定
段落 ID、源文件 Hash 与解析文本行号；词面匹配只用于定位，不自动判定章节受到支撑。

## 2. 离线复验

编辑工作区内的三个 JSON 后，执行 `REVISION_GUIDE.md` 中生成的命令：

```bash
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --disclosure-sections <workspace>/disclosure_sections.json \
  --claim-plan <workspace>/claim_plan.json \
  --claims <workspace>/claims.json
```

三个修订文件仍然都是可选的。命令会创建新 Run，复用经过 Hash 校验的输入快照
和检索证据，新 Qwen/CNIPA 调用为 `0/0`。

## 3. 准备审核 JSON

审核必须针对最终待放行 Run 的
`artifacts/claim_evidence_review.json`。如果 `revalidate` 创建了新 Run，
必须使用新 Run 的 `input_sha256`、`claims_sha256` 和完整 feature 列表，
不能沿用父 Run 的 Claims Hash。

```json
{
  "schema_version": "claim_evidence_decision_v1",
  "reviewer_type": "owner_accepted_gpt",
  "reviewer_label": "独立 GPT 复核，由项目所有者接受",
  "reviewed_at": "2026-07-20T00:00:00Z",
  "input_sha256": "<来自 claim_evidence_review.json>",
  "claims_sha256": "<来自 claim_evidence_review.json>",
  "overall_verdict": "PASS",
  "legal_opinion_provided": false,
  "entries": [
    {
      "feature_id": "TF-001",
      "verdict": "SUPPORTED",
      "note": "材料位置已逐项核对。"
    }
  ],
  "notes": "项目 Gate 复核，不构成法律意见。"
}
```

允许的 `reviewer_type`：

- `owner_accepted_gpt`
- `human_reviewer`
- `patent_professional`

类型是提交者声明，Agent 不验证身份或执业资格。逐项结论只能是
`SUPPORTED`、`PARTIAL` 或 `UNSUPPORTED`，并且必须恰好覆盖全部 feature。
只有全部为 `SUPPORTED` 时整体结论才能是 `PASS`；其它情况必须是 `REWORK`。
`legal_opinion_provided` 必须为 `false`。

## 4. 创建独立审核记录

```bash
python -m patent_agent record-review \
  --run-id <final_run_id> \
  --review <review.json>
```

命令在 `outputs/reviews/<run_id>/` 下创建：

- 原始 `submitted_review.json`
- 规范化 `review_record.json`
- 可读 `review_record.md`
- 带文件 SHA-256 的 `review_manifest.json`

审核包记录 Run state、Run Manifest、输入、Claims、Claim–Evidence 和原始审核文件
之间的 Hash 绑定。它不写入 `runs/<run_id>/`，因此不会改写不可变 Run 历史。
