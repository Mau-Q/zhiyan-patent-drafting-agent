# Quality Center 真实案例 Pilot V0.3 至 V0.3.5 汇总

## V0.3.5 结构化交底书 Pilot

- **Anonymous case ID**: `QC-LINEAGE-PILOT-001`
- **Run ID**: `20260717155836-c62283c1` (the only new real Run in V0.3.5)
- **Frozen input**: unchanged `c62283c1` Case hash suffix; 5,659 effective characters; fixed `PP-002`
- **Qwen**: real OpenAI-compatible Qwen calls passed
- **CNIPA**: real vendored tool; `Q-001`, `Q-002`, `Q-004`, `Q-005`, `Q-007` were `zero_results`; `Q-003`, `Q-006` were `tool_error`; 0 records
- **Aggregate search status**: `partial_no_records`
- **Fixture**: not authorized and not used
- **Difference analysis**: `search_incomplete_no_comparable_prior_art`; 4 target features, 0 comparisons, 0 candidate distinguishing features, 4 solution-derived Claim drafting candidates
- **Disclosure generation mode**: `structured_sections`; Qwen returned the 8 contract fields as JSON
- **Required fields**: complete
- **Section recovery**: not attempted; `status=not_needed`
- **Basic content check**: passed; 0 Issues
- **Markdown**: rendered by `deterministic_structured_sections_v1`; 0 Markdown fences; SHA-256 `f737407862c69aea6175e4fd655b631cb27a0305dc8d84bc8ce17a8ea1a7b90c`
- **Structured disclosure**: SHA-256 `c9417a34eedf3248dc6dc07dcfad94af67176df22961f1442b1e44a7682634de`
- **Claim Plan**: method and system; 2 independent plans; SHA-256 `7a927e0c75cb6c89102df231d6f365bea9cae89a8fcac2705c72ad98e197a536`
- **Claims**: 4 total — independent/dependent method and independent/dependent system; JSON SHA-256 `dc6f0be560b081f96e7e6a70e9367d716f9311ff138d7f7fbd40bb9632440a20`
- **Claim Validation**: passed; 0 Issues; SHA-256 `bf780ab3738cfe8f47c758278c0e1e23f9a1f6140c01637f92e75bb2b980fb4e`
- **DOCX**: generated; SHA-256 `80da0036f030702102ce0ce93f4aa85f4ca29b359ae6d36b43040bba2db27052`; `visual_qa_status=not_run`
- **Final status**: `completed_with_warnings`
- **Pilot Verdict**: `PILOT_PASS_WITH_ISSUES`
- **Independent delivery-package acceptance readiness**: yes

The structured contract removed the prior engineering blocker: new Runs never ask Qwen for a whole Markdown document and do not call heading recognition, equivalent-title mapping, fence normalization, section insertion, reverse parsing, or model-authored full-document revision. Markdown and DOCX are derived from `disclosure_sections.json`. Remaining Issues are the two CNIPA tool failures and absence of comparable records, the need for professional patent review, the Markdown-only source-material scope, and the lack of human DOCX page review. None blocks the completed V0.3.5 core workflow.

Historical Run `20260717145207-c62283c1` remains read-only and unchanged. Its prior-art query, prior-art aggregate, difference-analysis, invalid-disclosure, and recovery-response hashes still match the V0.3.4 record.

## V0.3.4 Markdown 结构规范化确认

- **Run ID**: `20260717145207-c62283c1` (the existing Run was resumed exactly once)
- **Allowed normalization**: only a unique unclosed whole-document `markdown`, `md`, or plain backtick fence on the first non-empty line
- **Actual raw structure**: one unmatched `mermaid` fence at line 72, inside the document rather than around the whole document
- **Normalization result**: `failed`; `ambiguous_markdown_fence`; `fence_count=1`; `first_fence_line=72`
- **Content change**: none; raw disclosure SHA-256 remains `be76a38bce03a53ab3048edf734452e38d682abc4aa0abf4eeb176bd96d209b4`; no normalized artifact or normalized SHA-256 was created
- **Qwen on V0.3.4 resume**: not called; the existing recovery response was preserved but not consumed because normalization failed first
- **CNIPA / difference analysis**: not repeated; query-results SHA-256 remains `f939e23f1e723953081a0e45768975ae18a80bed87d2049f9eba8c6f9e9aa009`, difference-analysis SHA-256 remains `eebe808136780b81a882a6920df7e9a41fe479b745350e8d4829e1be950d3c8a`
- **Missing sections**: no new semantic recheck was permitted after structural failure; historical V0.3.3 evidence remains three sections before recovery and `BENEFICIAL_EFFECTS`, `EMBODIMENTS` after recovery
- **Disclosure / Claim Plan / Claims / Validation / Export**: not generated
- **Aggregate search status**: unchanged `partial_no_records`
- **Final Run status**: `failed`
- **Pilot Verdict**: `PILOT_BLOCKED`
- **Delivery-package acceptance readiness**: no

Offline evidence is positive for the narrowly authorized mechanism: 74 tests pass, and a sanitized Fake flow removes only an unclosed first-line whole-document fence, performs one missing-section recovery, preserves existing non-empty sections, then completes six method/system Claims, Claim Validation, and Export with complete hashes. A compatible saved recovery response is also reused without a model call. The real draft does not satisfy that safe-normalization precondition, so V0.3.4 correctly stops rather than modifying a Mermaid block whose intended boundary is unknown.

## V0.3.3 交底书章节恢复确认

- **Anonymous case ID**: `QC-LINEAGE-PILOT-001`
- **Run ID**: `20260717145207-c62283c1` (the existing V0.3.2 Run was resumed)
- **Frozen input**: unchanged `c62283c1` snapshot; fixed `PP-002`
- **Recovery model**: real Qwen; exactly one targeted call
- **Requested fields**: `technical_field`, `beneficial_effects`, `embodiments`
- **Response shape**: all three fields present, non-empty strings, no Markdown code fences
- **Recovery result**: `TECHNICAL_FIELD` recovered; `BENEFICIAL_EFFECTS` and `EMBODIMENTS` still missing after deterministic merge and semantic revalidation
- **Original-draft structural evidence**: one unmatched Markdown fence marker; the recovery mechanism did not rewrite or repair existing sections
- **Recovery state**: `failed`; `section_recovery_failed`
- **CNIPA**: not repeated; existing 7-query evidence unchanged at 5 `zero_results`, 2 `timeout`, 0 records
- **Difference analysis**: not repeated; existing artifact hash unchanged
- **Fixture**: not authorized and not used
- **Aggregate search status**: `partial_no_records`
- **Disclosure**: no valid disclosure artifact
- **Claim Plan / Claims / Validation / Export**: not run
- **Second recovery / full-document regeneration / new Run**: none
- **Pilot Verdict**: `PILOT_BLOCKED`
- **Delivery-freeze readiness**: no

Offline evidence is positive for the mechanism itself: 62 tests pass, and an explicit Fake full flow starts with one missing required section, calls recovery once, then completes six method/system claims, Claim Validation, Export, and required hashes with Fixture labeling. The sole real confirmation did not satisfy the final semantic contract, so no online downstream quality claim is made.

## V0.3.2 部分检索恢复复跑

- **Anonymous case ID**: `QC-LINEAGE-PILOT-001`
- **Run ID**: `20260717145207-c62283c1`
- **Frozen input**: same `c62283c1` Case hash suffix; fixed `PP-002`
- **Qwen real calls**: stage-level calls completed for candidate generation, query planning, difference analysis, disclosure preview, and disclosure generation; the last response failed the semantic-section contract
- **CNIPA**: 7 real vendored-tool queries; 5 `zero_results`, 2 `timeout`, 0 records
- **Query evidence**: persisted atomically as stable `Q-001` through `Q-007`; real observation confirmed the file existed at `1/7 in_progress`
- **Fixture**: not authorized and not used
- **Aggregate search status**: `partial_no_records`
- **Difference analysis**: completed as `search_incomplete_no_comparable_prior_art`; 4 target features, 0 comparisons, 0 candidate distinguishing features, 4 solution-derived Claim drafting candidates
- **Disclosure preview**: completed
- **Disclosure**: blocked; generated content lacked `TECHNICAL_FIELD`, `BENEFICIAL_EFFECTS`, and `EMBODIMENTS`; invalid raw output remains only in the ignored Run
- **Claim Plan / Claims / Validation / Export**: not run
- **Pilot Verdict**: `PILOT_BLOCKED`
- **Delivery-freeze readiness**: no

The search-recovery change passed its real-path objective: mixed timeout/zero-result evidence no longer loses prior results or blocks the workflow at `search_prior_art`. No retry, query rewrite, alternate provider, Fixture fallback, same-Run recovery, or second Run was performed after the unrelated disclosure contract blocker.

## V0.3.1 阻断修复复跑

- **Anonymous case ID**: `QC-LINEAGE-PILOT-001`
- **Run ID**: `20260717143158-c62283c1`
- **Frozen input**: same `c62283c1` Case hash suffix as V0.3; materials were not reorganized
- **Qwen real call**: yes; candidate generation and prior-art query planning passed
- **Patent points**: 4
- **Selected candidate**: `PP-002`, using the frozen Pilot selection response
- **CNIPA**: real vendored tool invoked for 7 queries; aggregate statuses were `zero_results` and `timeout`
- **Per-query status evidence**: unavailable because the current fatal mixed-status branch raises before persisting `query_results`; no rerun was performed to reconstruct it
- **Fixture**: not authorized and not used
- **Stop stage**: `search_prior_art`
- **Difference analysis / Disclosure / Claim Plan / Claims / Validation / Export**: not run
- **Original blocker 1**: closed in code and offline regression via `no_comparable_prior_art`; not reached in this real rerun
- **Original blocker 2**: closed in code and sanitized semantic-structure Fixture regression; not reached in this real rerun
- **Pilot Verdict**: `PILOT_BLOCKED`
- **Delivery-freeze readiness**: no; the real end-to-end path remains incomplete

No CNIPA retry, query rewrite, Prompt quality tuning, alternate provider, Fixture fallback, or second Run was performed.

## V0.3 历史结果

- **Anonymous case ID**: `QC-LINEAGE-PILOT-001`
- **Technical theme**: versioned evidence lineage plus per-QA incremental invalidation based on source identity, content hash, and evidence relocation
- **Source files**: 16 total; 6 documents, 8 source-code files, 2 automated-test files
- **Material size**: 5,659 effective characters
- **Run ID**: `20260717130922-c62283c1`
- **Qwen real call**: yes; preflight and multiple workflow stages succeeded; one disclosure call timed out and one same-Run recovery failed the semantic Markdown contract
- **CNIPA**: 7 real queries; all `zero_results`; 0 hits; no Fixture
- **Patent points**: 4
- **Auto-selected candidate**: `PP-002`
- **Selection rule**: `pilot_auto_selected / highest_ranked_candidate_within_fixed_scope`
- **Difference-analysis conclusion**: `REJECT`; 4 grounded target features and 0 comparisons, but distinguishing-feature reasons incorrectly imply non-disclosure despite no comparable records
- **Disclosure conclusion**: `REJECT`; no valid disclosure Artifact was produced
- **Claim Plan conclusion**: `REJECT`; not generated after the disclosure blocker
- **Claims**: 0; no claim types produced
- **Claim Validation**: `not_run`
- **Issue counts**: SOURCE_MATERIAL 0; PATENT_POINT 2; QUERY_PLANNING 1; CNIPA_EXTERNAL 0; DIFFERENCE_ANALYSIS 1; DISCLOSURE 1; downstream Claim/Validation/Export issues 0 because those stages did not run
- **Pilot Verdict**: `PILOT_BLOCKED`
- **Next-stage development needed**: yes, but only under separate authorization—generic zero-result difference-language enforcement and sanitized reproduction of the disclosure semantic-contract failure

The Pilot used real Qwen and real CNIPA, did not use Fixture fallback, did not create a second Run, and stopped without entering parsing enhancement, support-matrix, document-quality optimization, or delivery-freeze work.
