# Patent Agent 技术评价合同

## 目的与边界

本合同规定后续项目/UAT/专业复核如何记录专利草案的材料忠实度、可追溯性、修订成本和
审核处置。它不组织专业审核、不替代法律意见、不执行 CNIPA/Qwen，也不预设通过阈值。

```text
THRESHOLDS = RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD
LEGAL_CONCLUSION = NOT_PROVIDED
PROFESSIONAL_RESULT = FUTURE_FIELD_ONLY
CNIPA_GENERALIZATION = HOLD
```

## 评价集设计

推荐在执行前冻结 3–5 个已授权、已脱敏、结构不同的真实技术材料 Case，至少覆盖：

- 方法 + 系统保护主题；
- 不同长度/结构的材料；
- 至少一个真实 `complete_with_records` 或诚实外部失败/零结果状态；
- 至少一个需要修订/复验的已知问题；
- 一个明确 Fake/Fixture 工程路径只用于合同验证，不混入真实效果汇总。

每个 Case 固定：

```text
case_id
confidentiality_classification
input_snapshot_sha256
material_reference_version
selected_patent_point_id
workflow_mode
provider/search classification
reference_feature_checklist
reviewer roles and identity-verification status
```

专业 reviewer 只在实际参与后填写专业字段；不能用 owner、GPT 或普通 reviewer 代填。

## 评价程序

1. 在 Run 前冻结材料和 feature checklist；Human 按真实意图选择一个 Patent Point。
2. 保存中断请求/响应、Run state、query-level CNIPA 状态、全部必要 Artifact 和 Manifest。
3. 自动 Gate 后，由材料 reviewer 逐 feature 对照原材料，不因 `0 Issue` 自动放行。
4. 若为 REWORK，使用 `prepare-revision`/`revalidate`；保存 parent/child、相同输入、复用
   Hash、新外部调用数和变更 Hash。
5. 专业 reviewer（若有）在独立记录中给出处置，不修改不可变 Run。
6. 每次重试/重跑为新 attempt/Run；不能只展示最好一版。
7. 真实、Fake、Fixture、部分失败、零结果和 best-effort 分层汇总。

## 指标合同

### T1. Material fidelity

- **测量内容**：交底书/Claims 的技术事实、关系、顺序、参数和效果是否忠实于材料。
- **单位/标签**：逐 feature/statement `SUPPORTED | PARTIAL | UNSUPPORTED |
  NOT_JUDGABLE`。
- **判断者**：熟悉原材料的 Human reviewer；专业法律判断另计。
- **必要证据**：输入 Hash、statement、材料 locator/excerpt、review note。
- **可接受解释**：评价材料支撑，不等于专利法判断。
- **不证明**：新颖性、创造性、充分公开、授权可能性。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T2. Unsupported/material-external feature count

- **测量内容**：材料外 feature、效果、参数、顺序或实现关系的数量与严重度。
- **单位/标签**：`count` + `LOW | MATERIAL | CRITICAL` + error category。
- **判断者**：材料 reviewer；分歧时保留双方标签。
- **必要证据**：Claim/section、原材料、候选 locator、具体不支持原因。
- **可接受解释**：自动 Gate 阻断项和最终草案遗留项分开报告。
- **不证明**：零计数表示专业专利质量通过。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T3. Claim-feature locator usefulness

- **测量内容**：候选段落是否帮助 reviewer 快速找到与 feature 最相关材料。
- **单位/标签**：逐 feature `DIRECTLY_USEFUL | USEFUL_AFTER_SEARCH | NOT_USEFUL |
  MISSING`；可附首次命中排名。
- **判断者**：实际使用审核包的材料 reviewer。
- **必要证据**：feature、候选 paragraph IDs/行号、reviewer选择和耗时。
- **可接受解释**：评价候选定位可用性，不把词面最高分当语义支持。
- **不证明**：自动 locator 能独立裁决 Claim 支撑。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T4. Draft structural completeness

- **测量内容**：预定义交底书核心章节、Claim Plan、Claims、Validation、Manifest 是否存在
  且 schema/引用关系可解析。
- **单位/标签**：逐 Artifact/section `PRESENT_VALID | PRESENT_INVALID | MISSING |
  NOT_REQUESTED`。
- **判断者**：技术 reviewer。
- **必要证据**：Run state、schema、Artifact path/Hash、deterministic validation。
- **可接受解释**：说明工程结构完整性。
- **不证明**：内容专业、法律有效或版式已验收。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T5. CNIPA result traceability

- **测量内容**：query、query status、记录、去重、来源和聚合状态是否可追溯。
- **单位/标签**：逐 query `SUCCESS | ZERO_RESULTS | ERROR | TIMEOUT`；Run 记录 mode/status。
- **判断者**：技术 reviewer。
- **必要证据**：queries、query_results、prior_art、Manifest、fixture authorization。
- **可接受解释**：只说明外部编排和状态真实性。
- **不证明**：完整查新、Recall、precision 或“没有现有技术”。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T6. Difference-analysis usefulness

- **测量内容**：返回记录内的 feature/record 比较是否帮助 reviewer理解已披露/部分披露/
  未见披露及限制。
- **单位/标签**：逐 comparison `USEFUL | PARTIALLY_USEFUL | MISLEADING |
  NOT_JUDGABLE`。
- **判断者**：理解材料和返回记录的 reviewer；法律意义由专业 reviewer另评。
- **必要证据**：target feature、publication record、comparison、limitations。
- **可接受解释**：只在实际返回记录范围内评价。
- **不证明**：新颖性、创造性、FTO 或检索完整性。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T7. Human revision effort

- **测量内容**：从收到草案到完成预定义可复验修订所需 Human 工作。
- **单位/标签**：分钟、编辑 statement/feature 数、review rounds。
- **判断者**：执行修订的 reviewer + 计时记录。
- **必要证据**：开始/结束时间、问题清单、变更 Artifact Hash、review round。
- **可接受解释**：只比较同一材料或配对任务。
- **不证明**：所有专利场景的成本或生产力。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T8. First-draft task time

- **测量内容**：新 Run 启动到最终 Artifact 终态的墙钟与阶段时间，Human 等待另列。
- **单位/标签**：秒/分钟；Run status；Qwen/CNIPA request count。
- **判断者**：Run timing/技术 reviewer。
- **必要证据**：stage timings、interrupt timestamps、external statuses、attempt ID。
- **可接受解释**：Human 选择等待、外部响应和生成阶段分开报告。
- **不证明**：跨网络/模型的普遍速度优势。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

### T9. Revision/revalidation integrity

- **测量内容**：child 是否保持相同输入、正确 parent、复用证据 Hash、记录变更 Hash并
  重跑确定性检查。
- **单位/标签**：`PASS | FAIL` + 逐 invariant 结果。
- **判断者**：技术 reviewer；可用自动 Hash 检查辅助。
- **必要证据**：parent/child run.json、Manifest、input Hash、reused/new-call fields。
- **可接受解释**：只有全部 invariant 有证据时才为 PASS。
- **不证明**：修订内容已获专业批准或所有语义问题已消失。
- **阈值**：该指标是合同完整性检查；具体内容效果仍 `RECORD_ONLY`。

### T10. Professional reviewer disposition

- **测量内容**：实际专利专业 reviewer 对草案下一步可用性的处置。
- **单位/标签**：仅允许：

  ```text
  CAN_CONTINUE_REVIEW
  NEEDS_MAJOR_REVISION
  NOT_USABLE
  NOT_REVIEWED
  ```

- **判断者**：实际参与且项目记录为专业 reviewer 的人员；身份验证方式必须另记。
- **必要证据**：review record、review scope、reviewer role、Claims/input Hash、note。
- **可接受解释**：这是未来专业评价字段，不是 Agent 自动输出。
- **不证明**：法律意见、授权承诺、新颖性/创造性/FTO 结论。
- **阈值**：`RECORD_ONLY / PROJECT_OWNER_TO_SET_THRESHOLD`。

## 最小记录格式

```json
{
  "case_id": "patent-eval-001",
  "input_snapshot_sha256": "...",
  "run": {
    "run_id": "...",
    "parent_run_id": null,
    "selected_patent_point_id": "...",
    "workflow_mode": "strict",
    "provider_mode": "real|fake",
    "search_mode": "real_cnipa|fixture",
    "search_status": "...",
    "fixture_fallback_authorized": false,
    "manifest_sha256": "..."
  },
  "metrics": {
    "T1": [], "T2": [], "T3": [], "T4": [], "T5": [],
    "T6": [], "T7_minutes": null, "T8_seconds": null,
    "T9": null, "T10": "NOT_REVIEWED"
  },
  "review": {
    "reviewer_type": "...",
    "reviewer_identity_verified": false,
    "legal_opinion_provided": false,
    "artifact_hashes": {}
  }
}
```

不得保存凭据、未授权材料全文、完整外部 payload、敏感 Prompt 或虚构 reviewer 身份。

## 汇总与表述规则

- real、Fake、Fixture、zero-results、partial、best-effort 分层报告。
- 自动 Gate、材料 review、专业 disposition 三层不得合并成一个“质量通过”。
- 报告全部 REWORK/失败和重试；不能只取最佳 Run。
- 小样本报告 Case 数和原始标签，不外推总体授权或检索质量。
- 无专业 reviewer 时，T10 必须为 `NOT_REVIEWED`。
- `owner_accepted_gpt` 只能按其真实主体记录，不能映射为专业 reviewer。

## 停止规则

出现以下任一项时记录 `POTENTIAL_REOPEN_CANDIDATE`，停止评价层救援：

- Manifest/输入/parent lineage 断裂；
- Fixture 被当作真实成功；
- difference analysis 超出返回记录；
- current representative Case 反复出现同类材料外高严重度 feature；
- 平台无法表达已有 Human Gate 或真实状态语义。

是否 reopen 仍需新 Strategy Gate；本合同不修改 Runner、Prompt、Claim/CNIPA 逻辑。
