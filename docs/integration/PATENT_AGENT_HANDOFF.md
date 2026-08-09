# Patent Agent 集成交接

## 交接结论

Patent Agent 当前是本地、文件状态驱动、可中断/恢复的 CLI 工作流。平台必须把 Human
专利点选择暴露为正式节点，不能包装成“一次请求自动完成”。

正式入口：

```text
python -m patent_agent
```

Agent 不提供 Web API；HTTP endpoint、队列、数据库和用户系统由平台负责。

## 1. Supported input

一个 Case 目录，至少含 `case.yaml` 和其引用的可读技术材料。支持的材料后缀由当前
仓库合同定义，包括 Markdown/TXT、Office、PDF 和常见源码文件。Case 应位于被忽略的
`local_cases/`，凭据位于被忽略的 `.env`/进程环境。

输入只作为待审技术材料，不授权自动法律判断。材料、Patent Point 或 query plan 改变时
必须新建 Run，不能复用旧 revision lineage。

## 2. Start-run invocation

真实运行会调用 Qwen/CNIPA，必须有显式授权、配置和预算：

```bash
# From the repository root
python -m patent_agent doctor
python -m patent_agent run --case local_cases/my_case
```

默认 `flow_first`。需要严格失败关闭时：

```bash
python -m patent_agent run \
  --workflow-mode strict \
  --case local_cases/my_case
```

离线工程 Demo：

```bash
python -m patent_agent run \
  --fake \
  --case demo_cases/fictional_adaptive_cache
```

Fake/Fixture 只能证明离线闭环，最终必须保持 Demo 分类。

## 3. PATENT_POINT_SELECTION interrupt

`run` 生成候选后以退出码 `10` 正常暂停，并写出：

```text
runs/<run_id>/run.json
runs/<run_id>/patent_points.json
runs/<run_id>/interrupts/patent_point_selection_request.json
```

`run.json` 应包含：

```text
status = waiting_for_patent_point_selection
pending_action = PATENT_POINT_SELECTION
input_snapshot.path / input_snapshot.sha256
```

平台处理退出码 `10` 时应进入“等待用户选择”，不是失败重试。候选标题/说明来自已保存
interrupt request；UI 不得自己重新生成候选。

## 4. Selection response

响应必须只选择请求中存在的一个 ID：

```json
{
  "selected_ids": ["PP-001"],
  "notes": "用户选择说明，可选"
}
```

平台必须保存：request Hash、response 原文/Hash、选择时间、用户动作身份，以及对应
`run_id/input_sha256`。不应由后端默认选择第一个候选。

## 5. Resume

首次提交选择：

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response local_cases/my_case/selection.json
```

选择已持久化、后续阶段失败时，可从同一 snapshot 恢复：

```bash
python -m patent_agent resume --run-id <run_id>
```

Resume 使用 Run 内输入 snapshot；原 Case 目录删除后仍应保持历史 Run 可读。平台不能在
Resume 前替换 `runs/<run_id>/inputs`。

## 6. Run status

```bash
python -m patent_agent status --run-id <run_id>
python -m patent_agent status --run-id <run_id> --summary
```

主要状态：

```text
waiting_for_patent_point_selection
running
completed
completed_with_warnings
demo_completed_with_fixture
failed
```

历史状态还可能有 `quality_gate_failed`。消费者必须同时读取：

```text
workflow_mode
provider_mode / search_mode / search_status
allow_fixture_fallback
best_effort.used / events
warnings / error / pending_action
external_checks
quality_gate / claim_validation
```

## 7. Final artifacts

主要结构化/派生输出：

```text
run.json
prior_art/queries.json
prior_art/query_results.json
prior_art/prior_art.json
artifacts/difference_analysis.json
artifacts/disclosure_sections.json
artifacts/disclosure_evidence_review.{json,md}
artifacts/claim_plan.json
artifacts/claims.{json,md}
artifacts/claim_validation.json
artifacts/claim_evidence_review.{json,md}
artifacts/disclosure.md
artifacts/disclosure.docx (optional)
artifacts/manifest.json
```

`disclosure_sections.json` 是交底书主业务合同；Markdown/DOCX 是派生输出。平台应保存
Artifact path、Hash、schema、classification、warning 和 review status，不要只存 DOCX。

## 8. Manifest

`runs/<run_id>/artifacts/manifest.json` 记录：

- Artifact 路径和 SHA-256；
- workflow/search/real-or-Fixture 分类；
- best-effort 和 limitations；
- DOCX `generated/render_check/visual_qa` 三类不同状态；
- revision 时的 parent、外部证据复用和变更 Hash。

平台读取 Artifact 前应校验 Manifest；历史 Artifact 不应被原地覆盖。`docx_generated=true`
不等于自动渲染或人工视觉 QA 通过。

## 9. Real / Fake / Fixture classification

| Classification | Meaning | UI wording |
|---|---|---|
| real Qwen + real CNIPA | 真实外部调用，仍需看 query status | “真实外部运行；检索状态为 …” |
| real + `complete_zero_results` | 查询完成但未命中 | “零结果，不代表无现有技术” |
| real + partial/failed | 部分/全部查询异常 | 展示每条状态和限制 |
| `--fake` / Fixture | 确定性离线工程路径 | “Demo/Fixture，不是真实检索” |
| explicit fixture fallback | 仅明确 Demo 授权 | 始终保持 Demo classification |

正式模式不会静默使用 Fixture。平台不得把 `demo_completed_with_fixture` 映射成真实成功。

## 10. Error / status semantics

| Exit code | Meaning |
|---:|---|
| 0 | 成功完成当前命令 |
| 10 | 正常等待 Human Patent Point 选择 |
| 20 | 配置、Case 或输入 snapshot 错误 |
| 21 | Qwen/模型错误 |
| 22 | 解析/结构化输出合同错误 |
| 23 | strict 下全部检索查询失败 |
| 24 | 阻断性质量错误 |
| 25 | 必需 DOCX 导出失败 |
| 70 | 内部错误 |
| 130 | 用户中断 |

`flow_first` 的可恢复降级必须展示 warnings/best-effort；退出码 0 不能覆盖 Artifact 内的
`completed_with_warnings`。`zero_results` 是成功查询状态，但没有专利性含义。

## 11. Parent / revision relationship

当前修订流程：

```bash
python -m patent_agent prepare-revision --run-id <completed_run_id>
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --disclosure-sections <workspace>/disclosure_sections.json \
  --claim-plan <workspace>/claim_plan.json \
  --claims <workspace>/claims.json
```

child Run 必须保留：

```text
parent_run_id
same input_sha256
reused external evidence SHA-256 map
new_external_calls.qwen/cnipa
parent/revision Artifact hashes and changed flags
new validation/review status
```

材料、Patent Point 或 query plan 变化时，新建 Run；不要在 wrapper 中伪造 revision。

外部 review 可独立记录：

```bash
python -m patent_agent record-review \
  --run-id <final_run_id> \
  --review <claim_evidence_decision.json>
```

reviewer type 是提交者声明，Agent 不验证身份；`legal_opinion_provided` 必须为 false。

## 12. Fields the platform must preserve

最低保留：

```text
run_id / schema_version / timestamps
input_sha256 / input_snapshot path+hash
source case identity (sanitized)
workflow_mode / status / current_stage / pending_action
Patent Point request+response identity / selected_patent_point_id
provider_mode / search_mode / search_status / query-level statuses
fixture authorization / best_effort / warnings / errors
quality_gate / claim_validation / review release status
Artifact paths / schema / SHA-256 / classification
parent_run_id / external evidence reuse / new external calls / changed hashes
DOCX generated / render_check / visual_qa states
```

平台不得保存 API Key、完整 connection string、未授权材料副本、敏感 Prompt 或原始外部
payload 到日志。

## 13. Responsibilities NOT owned by Patent Agent

- Web/API endpoint、队列、任务调度和产品 orchestration；
- 数据库、对象存储、用户/auth/权限、审计账号、billing；
- UI、Patent Point 选择页面、Artifact viewer 和 diff viewer；
- 专业 reviewer 组织、身份核验、UAT 和用户招募；
- 完整现有技术检索、第二检索源或通用 CNIPA Recall；
- 新颖性、创造性、FTO、法律有效性或授权概率判断；
- PPT、视频、Demo 网站和竞赛提交行政。

## Integration stop rule

若真实平台接入无法表达 Human Gate、输入/Run identity、query-level 状态、Fixture 分类或
Artifact/revision lineage，应记录具体预期/实际和受影响 Artifact：

```text
POTENTIAL_REOPEN_CANDIDATE
```

不要以自动选点、吞掉 warning、把 Fixture 改名或改写 Manifest 来绕开合同。
