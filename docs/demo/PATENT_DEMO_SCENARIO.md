# Patent Agent 技术 Demo 场景

This document defines Agent-side technical capabilities worth surfacing.

It does not define the final whole-product Demo,
UI implementation, backend architecture, or competition video.

## Technical sequence

```text
technical material
→ patent-point candidates
→ Human selection
→ CNIPA state
→ difference analysis
→ Claim Plan / Claims
→ material locator
→ revision/revalidation lineage
```

现场可实时展示 UI 对既有 Agent 输出的操作，但不得把预生成 Run、Fixture 或截图描述为
此刻完成的真实外部调用。

## Evidence set

- Human Gate 可用 Fictional Fake Demo，只证明中断/Resume 工程路径，必须标记
  `FAKE/FIXTURE ENGINEERING DEMO`；
- 真实 CNIPA：Run `20260720102714-c62283c1`；
- 材料→Claim：Run `20260720165140-c62283c1`；
- revision flagship：parent `20260720113832-9c6dd159` 与 child
  `20260720122906-9c6dd159-rework`。

三组证据不是同一个 Run。每次切换必须展示 Run ID、input Hash 与历史案例标签，不能拼成
一条不存在的端到端历史。

## Storyboard

| # | Mode | Screen action | Agent-owned evidence | Technical point |
|---:|---|---|---|---|
| 1 | `LIVE_CORE` / `PREGENERATED` | 提交材料并开始 Run | Run/input snapshot identity | 输入快照不可变 |
| 2 | `LIVE_CORE` | 停在 Patent Point 候选 | interrupt request, exit `10`, `pending_action` | Human scope gate 是正式状态 |
| 3 | `LIVE_CORE` | 用户选一个 PP 并 Resume | selection response/hash, selected PP | Agent 不自动决定保护主题 |
| 4 | `PREGENERATED_EXISTING_EVIDENCE` | 展开真实 CNIPA 状态 | 7/7 query statuses, two records, Fixture flag | success/zero/error 按 query 留痕 |
| 5 | `LIVE_CORE` | 查看记录与 difference | five features, nine comparisons, limitations | 分析只覆盖实际返回记录 |
| 6 | `LIVE_CORE` | 打开 Claim Plan/Claims | selected PP, feature/Claim IDs | 先规划再生成 Claims |
| 7 | `LIVE_CORE` | 点击 Claim feature | candidate paragraph, source Hash, line range | 自动定位帮助复核，不自动裁决 |
| 8 | `PREGENERATED_EXISTING_EVIDENCE` | 展示 REWORK 和 child revision | parent/child, same input, five reused files, changed Hash, `0/0` calls | 受控修订不是再次自由生成 |
| 9 | `OPTIONAL` | 展开 review record | reviewer type, identity/legal flags, verdict | GPT second view 与专业审核分离 |

## Truthful state labels

| State | Required label | Must not say |
|---|---|---|
| Historical real run | `既有真实运行证据` | `实时成功` |
| Fixture demo | `Fake/Fixture 工程 Demo` | `CNIPA 已检索` |
| Zero result | `查询完成：0 条结果` | `无现有技术` |
| Candidate locator | `材料候选位置，待人工核对` | `材料支撑已验证` |
| Claim Validation pass | `已实现确定性规则通过` | `专利质量通过` |
| GPT review | `owner-accepted GPT second view` | `专业人员审核` |
| DOCX generated | `文档已生成` | `版式验收通过` |

## Failure, privacy, and acceptance boundaries

真实 CNIPA 不稳定时，预加载既有 Run，显示 Run ID、输入 Hash、query-level 状态、两条
publication records 和 `fixture_fallback_authorized=false`；不现场重试或切换 Fixture。
Demo 不获取 API Key、`.env`、私有材料全文、完整 Prompt/模型响应或原始 CNIPA payload。

技术验收至少要求 Human Gate 不会自动跳过、query-level 状态可展开、zero/partial/warning/
review-required 不隐藏、locator 标明 candidate-only、revision timeline 显示 parent、相同
输入、复用/新调用和变更 Hash，并且不作完整查新、法律结论或专业审核等价承诺。
