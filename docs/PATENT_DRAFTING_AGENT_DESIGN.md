# 智研项目专利撰写 Agent 设计说明书

> 文档基线：专利撰写 Agent `1.0.2`
>
> 状态基线：`PUBLIC_V1_0_2_RELEASED_THREE_CASE_PROJECT_GATE_PASS_OWNER_ACCEPTED_GPT_REVIEW`
>
> 核对日期：2026-07-20
>
> 产品形态：独立运行的本地 Agent 工作流与 CLI

# 1. 定位与边界

## 1.1 模块定位

专利撰写 Agent 面向**已经准备好技术材料、需要形成中文专利技术交底书和权利要求草案**的本地场景。它从 Case 材料出发，先分析候选专利点，在人工选择后执行现有技术检索、差异分析、结构化交底书生成、权利要求规划、权利要求起草、确定性校验和文档导出。

```mermaid
flowchart TD
    A["本地 Case 与技术材料"] --> B["材料解析与不可变输入快照"]
    B --> C["Qwen 生成候选专利点"]
    C --> D["人工选择一个专利点"]
    D --> E["CNIPA 查询规划与逐条检索"]
    E --> F["现有技术差异分析"]
    F --> G["DisclosureSections 结构化交底书"]
    G --> H["Claim Plan"]
    H --> I["权利要求草案与确定性校验"]
    I --> J["JSON / Markdown / DOCX / SHA-256"]
```

*图 1　总体工作执行流程：从本地技术材料、人工专利点选择和 CNIPA 检索，到结构化交底书、权利要求草案与可校验 Artifact。*

### 与专利检索工具的边界

| 模块 | 主要职责 |
|---|---|
| CNIPA Patent Gazette 工具 | 根据短技术查询词返回专利公报记录或明确的查询状态 |
| 专利撰写 Agent | 规划查询、持久化查询结果、分析当前返回记录、生成交底书和权利要求草案 |

Agent 优先复用 vendored CNIPA Patent Gazette 工具，不静默替换为其他检索源。当前返回记录只支持**本次检索范围内的辅助比较**，不支持自动形成正式查新、新颖性、创造性、授权、侵权或 FTO 结论。

### 与专业专利服务的边界

当前输出是 AI 辅助草案，不是可不经审核直接提交的最终申请文件。专利代理人或其他专业人员仍需审查：

- 技术事实与材料是否一致；
- 术语、保护主题和权利要求范围是否适当；
- 说明书是否具备充分公开和权利要求支撑；
- 是否需要补充实施例、参数范围、附图或实验依据；
- 是否符合目标法域和具体申请策略。

### 与现有本地解析服务的边界

当前版本使用项目自身的轻量解析路径和 vendored 文档工具，不连接、不改造用户已有的本地解析服务。后续如需接入，应作为独立阶段设计输入合同、失败语义和回归基线。

## 1.2 当前支持范围

- 本地 Case 目录；
- Markdown、TXT 和部分源代码文本；
- DOCX、PPTX、PPSX 的文本转换；
- 具有可提取文本层的 PDF；
- 中文技术材料和中文输出；
- Qwen OpenAI-compatible 结构化 JSON 调用；
- 3–5 个候选专利点生成；
- 人工选择一个专利点后跨进程 Resume；
- CNIPA 查询规划、查询级持久化、去重和五态聚合；
- 当前返回记录范围内的现有技术差异分析；
- 固定章节的结构化技术交底书；
- 方法、系统、设备、存储介质和程序产品等候选 Claim 类型规划；
- 独立权利要求与从属权利要求草案；
- Claim 编号、依赖、特征覆盖和禁止结论等确定性检查；
- JSON、Markdown、可选 DOCX 和 SHA-256 Manifest；
- 显式 Fake/Fixture 离线演示路径；
- Run 状态查询、失败留痕和已完成阶段跳过。

## 1.3 当前非目标

- 扫描 PDF、OCR 和复杂版面恢复；
- 图片、图表、SmartArt 和复杂表格的完整语义解析；
- 自动生成正式专利附图；
- 第二专利检索源或跨库检索融合；
- 正式查新报告、新颖性或创造性法律结论；
- 授权概率、侵权分析、FTO 或法律意见；
- Claim Element–Evidence 支撑矩阵；
- 充分公开、先行基础和深层语义支撑判断；
- 审查意见答复和多法域撰写；
- 专业最终权利要求或无人审核直接提交；
- 前端、FastAPI、Web API、服务部署、数据库和多用户系统；
- RAG、向量数据库、长期知识库和多 Agent 协商；
- 连接或重构用户现有本地解析服务；
- 原生 Windows 全版本矩阵支持；当前仅完成 Windows 11 + CPython 3.13 实机验收，3.12/3.14 和字体/Office 组合仍待验证。

---

# 2. 总体架构

## 2.1 分层架构

| 层级 | 主要组件 | 职责 |
|---|---|---|
| 入口层 | `patent_agent.cli`、`python -m patent_agent` | 接收命令、配置、Case、Run ID 和人工响应 |
| 编排层 | `PatentRunner`、`RunStore` | 控制有界阶段、人工中断、Resume、状态和错误 |
| 输入与解析层 | `DocumentParser`、vendored 文档工具、`pypdf` | 解析材料、形成统一文本和解析清单 |
| 模型适配层 | `QwenAdapter`、`FakeModelAdapter` | 隔离真实 Qwen 与确定性 Fake 路径 |
| 检索适配层 | `CnipaAdapter`、`FixtureCnipaAdapter` | 包装 vendored CNIPA 工具并区分真实/Fixture |
| 业务合同层 | `DisclosureSections`、difference/claim normalizers | 校验结构化交底书、差异分析、Claim Plan 和 Claims |
| 可靠性层 | 内容检查、Claim Validation、状态聚合 | 阻止无来源定量事实、未知公开号和确定法律结论 |
| 输出层 | Markdown renderer、DOCX exporter、Manifest | 生成可读文书、结构化资产、Hash 和导出状态 |

```mermaid
flowchart LR
    CLI["CLI"] --> Runner["PatentRunner"]
    Runner --> Store["RunStore"]
    Runner --> Parser["DocumentParser"]
    Runner --> Model["Qwen / Fake Adapter"]
    Runner --> Search["CNIPA / Fixture Adapter"]
    Runner --> Contracts["Pydantic + 确定性合同"]
    Contracts --> Exporter["Markdown / DOCX Exporter"]
    Store --> RunDir["runs/<run_id>/"]
    Parser --> RunDir
    Search --> RunDir
    Exporter --> RunDir
```

*图 2　分层架构：项目自有 Runner、Adapter、状态、业务合同和 CLI 均位于 vendor 目录之外；vendored Skill 只作为提示词、模板和工具来源。*

## 2.2 技术特点

1. **显式阶段编排**：当前使用 Python Runner 和文件状态机，不使用 LangGraph，也不采用开放式 Agent 循环。
2. **人工决策是正式节点**：专利点选择不是提示词建议，而是状态码 `10` 的可恢复中断。
3. **输入快照不可变**：新 Run 快照 Case；Resume 校验快照 Hash，不依赖原 Case 继续存在。
4. **结构化业务资产优先**：`disclosure_sections.json` 是交底书主业务合同，Markdown 和 DOCX 是派生输出。
5. **模型与确定性代码分工**：模型负责语义生成，程序负责 Schema、编号、依赖、Hash、检索状态和禁止结论检查。
6. **真实与演示严格分离**：Fixture 必须显式启用，并持续写入状态和 Artifact 分类。
7. **查询级恢复**：CNIPA 每条查询独立持久化，Resume 跳过已完成项，避免重复外部调用。
8. **双模式恢复**：默认 `flow_first` 对非安全性合同和外部失败使用可审计 best-effort；`strict` 保留失败关闭。两种模式都不把 Fixture、零结果或降级草案包装成真实成功。

---

# 3. 输入设计

## 3.1 Case 目录

一次新 Run 接收一个本地 Case 目录。目录通常包含：

```text
local_cases/my_case/
├── case.yaml
├── materials/
│   ├── technical_overview.md
│   ├── architecture.docx
│   └── prototype_notes.txt
└── selection.json        # 人工选择后再提供
```

`case.yaml` 示例：

```yaml
title: 一种基于冷热度预测与写放大约束的分层缓存自适应迁移方法及系统
language: zh-CN
contact:
  name: 待填写
  phone: 待填写
  email: 待填写
```

真实 Case、联系人信息和生成结果应放在被 Git 忽略的本地目录中，不进入源码归档。

## 3.2 材料类型与解析方式

| 输入类型 | 处理方式 | 当前限制 |
|---|---|---|
| `.md`、`.markdown`、`.txt` | UTF-8 文本直接读取 | 不恢复复杂版式 |
| 常见源代码文本 | 直接读取 | 只作为技术材料，不执行代码 |
| `.docx` | vendored `docx_to_md.py` | 侧重文本，不保证版式保真 |
| `.pptx`、`.ppsx` | vendored `pptx_to_md.py` | 图形、SmartArt 可能丢失 |
| 文本型 `.pdf` | `pypdf` 提取页面文本 | 不支持扫描件和 OCR |

### 输入质量前提

- Case 目录存在；
- 至少包含一个受支持材料；
- 材料可读且解析没有全部失败；
- 总有效字符数达到配置阈值；
- 新 Run 能生成输入快照和 SHA-256；
- 真实模式具有有效 Qwen 配置；
- Resume 时输入快照未缺失、未修改。

```mermaid
flowchart TD
    A["Case 目录"] --> B["枚举受支持材料"]
    B --> C["逐文件解析"]
    C --> D["parsed/manifest.json"]
    D --> E{"有效字符达到阈值？"}
    E -- "否" --> F["解析/质量错误，模型调用前停止"]
    E -- "是" --> G["合并 parsed/materials.md"]
    G --> H["保存 inputs/ 快照与 SHA-256"]
    H --> I["进入候选专利点分析"]
```

*图 3　输入与质量门禁：空材料、无文本层 PDF 或解析失败在 Qwen 调用前停止；有效输入被快照后才进入业务流程。*

## 3.3 模型与运行配置

真实 Qwen 模式从被忽略的 `.env` 或进程环境读取：

```dotenv
QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL_NAME=qwen3.7-plus
QWEN_API_KEY=
```

主要配置项：

| 配置 | 作用 | 默认/约束 |
|---|---|---|
| `workflow.mode` | 工作流失败策略 | 默认 `flow_first`；可选 `strict` |
| `qwen.timeout_seconds` | 单次模型超时 | `90` |
| `qwen.retries` | 模型请求重试次数 | `2` |
| `qwen.temperature` | 默认温度 | `0.2` |
| `qwen.max_tokens` | 最大输出 Token | `8192` |
| `qwen.response_format` | 结构化响应 | 必须为 `json_object` |
| `cnipa.timeout_seconds` | 单条 CNIPA 查询超时 | `240` |
| `cnipa.max_queries` | 查询数量上限 | `8` |
| `cnipa.allow_fixture_fallback` | 显式演示回退 | 默认 `false` |
| `parser.min_effective_characters` | 有效字符门槛 | `50` |
| `export.docx_required` | DOCX 是否阻断性必需 | 默认 `false` |
| `export.docx_font` | DOCX 配置字体 | `Noto Sans CJK SC` |

进程环境变量优先于 dotenv 文件。程序兼容既有 `CHUNK_QA_MODEL_*` 和 `DASHSCOPE_API_KEY` 变量，但不会打印密钥值。

Qwen Adapter 的所有业务调用均要求严格 JSON 对象，因此对支持混合思考的模型显式
发送 `enable_thinking=false`。这属于当前结构化输出与时延合同，不开放为运行时模式；
若未来评估思考模式，必须另建流式输出、JSON 修复、Token/成本和质量基准。

## 3.4 人工选择响应

新 Run 在候选专利点生成后写入：

```text
runs/<run_id>/interrupts/patent_point_selection_request.json
```

人工提交且只提交一个候选：

```json
{
  "selected_ids": ["PP-001"],
  "notes": "经人工审阅后选择。"
}
```

以下响应会被拒绝：

- `selected_ids` 为空；
- 同时选择多个候选；
- 选择的 ID 不在保存的请求中；
- 响应文件不存在或不是合法 JSON；
- Run 当前并非等待 `PATENT_POINT_SELECTION`。

---

# 4. 核心数据对象

| 对象 | 作用 | 关键内容 |
|---|---|---|
| Case Snapshot | 固定一次 Run 的输入 | `inputs/`、Case Hash、来源引用 |
| Parse Manifest | 记录逐文件解析结果 | 文件名、状态、有效字符数、错误摘要 |
| Run State | 持久化工作流状态 | run_id、阶段、完成阶段、待办、外部模式、错误 |
| Patent Point Candidate | 待人工选择的保护方向 | 稳定 ID、标题及模型分析内容 |
| Search Query Result | 单条 CNIPA 查询证据 | query ID、query、status、records、错误和耗时 |
| PriorArtRecord | 规范化专利记录 | 公开号、申请号、标题、申请人、日期、摘要、来源 |
| Difference Analysis | 当前记录范围内的差异分析 | 目标特征、comparisons、候选区别特征、限制 |
| DisclosureSections | 交底书主业务合同 | 标题、技术领域、背景、问题、方案、效果、实施方式 |
| Disclosure Evidence Review | 章节人工定位包 | 四个核心章节、稳定段落 ID、源文件 Hash、候选摘录 |
| Claim Plan | 权利要求规划 | 推荐类型、独立项必要特征、从属特征组、警告 |
| Claims | 权利要求草案 | 编号、类型、父项、正文、特征引用 |
| Claim Validation | 结构与专业质量确定性检查 | passed、issues、warnings、professional_quality |
| Artifact Manifest | 最终交付索引 | 路径、SHA-256、真实/Fixture 分类、DOCX 状态 |

## 4.1 `Run State`

逻辑示例：

```json
{
  "schema_version": "run_state_v1",
  "run_id": "20260717165038-841ec752",
  "status": "waiting_for_patent_point_selection",
  "current_stage": "wait_for_patent_point_selection",
  "completed_stages": [
    "load_case",
    "parse_materials",
    "analyze_patent_points",
    "wait_for_patent_point_selection"
  ],
  "pending_action": "PATENT_POINT_SELECTION",
  "provider_mode": "fake",
  "search_mode": null,
  "input_snapshot": {
    "path": "inputs",
    "sha256": "..."
  }
}
```

## 4.2 `PriorArtRecord`

```json
{
  "publication_number": "CNxxxxxxxxxA",
  "application_number": "CNxxxxxxxxx.x",
  "title": "示例专利标题",
  "applicant": "示例申请人",
  "filing_date": "2024-01-01",
  "publication_date": "2025-01-01",
  "abstract": "当前工具返回的摘要文本",
  "source_url": "https://...",
  "source_name": "CNIPA Patent Gazette",
  "retrieved_at": "2026-07-17T08:00:00Z"
}
```

不存在的字段允许为 `null`，但模型不得补造未由当前检索记录返回的公开号、链接、标题或申请人。

## 4.3 `DisclosureSections`

必要字段：

```json
{
  "title": "发明名称",
  "technical_field": "技术领域",
  "background": "背景技术",
  "technical_problem": "要解决的技术问题",
  "technical_solution": "技术方案",
  "beneficial_effects": "有益效果",
  "embodiments": "具体实施方式",
  "drawing_description": ""
}
```

合同特征：

- 7 个必要字段必须为非空字符串；
- `drawing_description` 可为空；
- 拒绝额外字段；
- 字段内部不得包含 Markdown 标题、代码围栏或解释性前言；
- 缺失必要字段时最多执行一次只针对缺失字段的定向补全；
- 补全不得覆盖已有非空字段；
- 最终由程序按固定章节顺序渲染 Markdown。

## 4.4 `Claim Plan` 与 `Claims`

`Claim Plan` 先于 Claims，负责确定：

- 推荐保护类型；
- 每类独立权利要求的技术主题和必要特征；
- 从属项进一步限定的特征组；
- 不宜进入权利要求的背景或排除特征；
- 检索不完整、零可比较记录或 Fixture 的限制。

Claims 只能在规划范围内生成。程序随后检查编号、父项、循环依赖、特征覆盖、禁止法律结论和无来源定量内容。

---

# 5. 工作执行流程

## 5.1 总体流程说明

完整流程分为新 Run 前半段、人工中断和 Resume 后半段。人工选择是唯一正常业务中断；其余失败进入结构化错误状态。

## 5.2 流程分解

### 阶段 A：加载 Case 与输入快照

1. 校验 Case 目录和受支持材料；
2. 计算 Case 内容 Hash；
3. 生成稳定 Run ID；
4. 建立 `inputs/`、`parsed/`、`interrupts/`、`prior_art/`、`artifacts/` 和 `logs/`；
5. 复制 Case 到 Run 输入快照；
6. 记录快照 Hash。

### 阶段 B：材料解析与候选专利点

1. 逐文件选择解析路径；
2. 写入解析清单；
3. 合并有效文本；
4. 执行最小有效字符门禁；
5. 通过 Qwen 或 Fake Adapter 生成 3–5 个候选专利点；
6. 规范化为稳定 `PP-001` 类 ID。

### 阶段 C：人工选择中断

```mermaid
sequenceDiagram
    participant U as "用户"
    participant C as "CLI"
    participant R as "PatentRunner"
    participant S as "RunStore"
    U->>C: "run --case ..."
    C->>R: "start(case)"
    R->>S: "保存输入快照与候选专利点"
    R->>S: "写入选择请求"
    R-->>C: "返回码 10"
    C-->>U: "run_id + pending_action"
    U->>C: "resume --run-id ... --response ..."
    C->>R: "resume(run_id, response)"
    R->>S: "校验快照 Hash 与候选 ID"
    R-->>U: "继续后半段流程"
```

*图 4　人工选择与跨进程 Resume：状态码 `10` 表示正常等待输入，不是失败。*

### 阶段 D：CNIPA 查询规划与检索

1. 根据选定专利点和材料规划不超过配置上限的短技术查询词；
2. 为查询分配稳定 `Q-001` 类 ID；
3. 每条查询独立调用 CNIPA Adapter；
4. 立即持久化查询结果；
5. Resume 时跳过已完成查询；
6. 规范化并去重专利记录；
7. 计算聚合检索状态。

```mermaid
flowchart TD
    A["Q-001 ... Q-n"] --> B["逐条调用 CNIPA"]
    B --> C{"单条状态"}
    C --> D["success"]
    C --> E["zero_results"]
    C --> F["timeout / transport / WAF"]
    C --> G["tool_error / parse_error"]
    D --> H["立即持久化"]
    E --> H
    F --> H
    G --> H
    H --> I["聚合状态"]
    I --> J["complete_with_records"]
    I --> K["complete_zero_results"]
    I --> L["partial_with_records"]
    I --> M["partial_no_records"]
    I --> N["failed"]
```

*图 5　CNIPA 查询级持久化与五态聚合：全部查询未正常完成且无记录时为 `failed`；`strict` 阻断，`flow_first` 带限制继续。*

检索状态语义：

| 聚合状态 | 含义 | 是否继续 |
|---|---|---:|
| `complete_with_records` | 查询正常完成且存在记录 | 是 |
| `complete_zero_results` | 查询正常完成但均无记录 | 是，必须附限制 |
| `partial_with_records` | 部分失败，但存在可比较记录 | 是，必须附限制 |
| `partial_no_records` | 部分正常、部分失败，且无记录 | 是，不得做区别判断 |
| `failed` | 全部查询失败且无正常完成 | `strict` 阻断；`flow_first` 以无可比较记录继续 |

`zero_results` 只表示该查询未命中，不能推导“现有技术不存在”。

### 阶段 E：差异分析与结构化交底书

1. 从选定专利点提取稳定目标特征；
2. 只允许引用本次返回的专利记录；
3. 有可比较记录时逐特征形成 comparison；
4. 无可比较记录时保留来自本方案的 Claim drafting candidates，但不声称其为区别特征；
5. 生成交底书预览；
6. Qwen 返回 `DisclosureSections` JSON；
7. Pydantic 校验字段；
8. 如有缺失，最多定向补全一次；
9. 程序确定性渲染 `disclosure.md`；
10. 执行基础内容检查。

```mermaid
flowchart TD
    A["技术材料 + 选定专利点"] --> B["目标特征"]
    C["当前 CNIPA 记录"] --> D{"有可比较记录？"}
    B --> D
    D -- "是" --> E["逐特征 comparison"]
    D -- "否" --> F["仅保留本方案保护候选"]
    E --> G["Difference Analysis"]
    F --> G
    G --> H["DisclosureSections 初次 JSON"]
    H --> I{"7 个必要字段齐全？"}
    I -- "否" --> J["一次定向字段补全"]
    J --> K["最终 Pydantic 校验"]
    I -- "是" --> K
    K --> L["程序固定章节渲染 Markdown"]
    L --> M["基础内容检查"]
```

*图 6　差异分析与结构化交底书：无可比较记录时不伪造区别特征；新 Run 不再走自由 Markdown 生成路径。*

### 阶段 F：Claim Plan、Claims 与 Validation

1. 根据差异分析和本方案特征生成 Claim Plan；
2. 不机械生成所有 Claim 类型；
3. 每个推荐类型必须存在独立项规划和从属特征组；
4. 候选区别特征必须进入规划；
5. 生成结构化 Claims；
6. 程序渲染 `claims.md`；
7. 执行确定性 Claim Validation；
8. 阻断性 Issue 存在时停止导出完成状态。

```mermaid
flowchart LR
    A["Difference Analysis"] --> B["Claim Plan"]
    B --> C["独立项必要特征"]
    B --> D["从属项进一步限定"]
    C --> E["结构化 Claims"]
    D --> E
    E --> F["编号与依赖检查"]
    F --> G["规划与特征覆盖检查"]
    G --> H["来源、定量和法律结论检查"]
    H --> I{"Validation Passed?"}
    I -- "是" --> J["claims.json + claims.md"]
    I -- "否" --> K["失败并保留 Issue 报告"]
```

*图 7　权利要求工作流：先规划、后起草、再由确定性规则收口。*

### 阶段 G：导出、Manifest 与完成状态

1. 保存所有核心 JSON；
2. 生成交底书 Markdown；
3. 生成权利要求 Markdown；
4. 尝试生成交底书 DOCX；
5. 分别记录 DOCX 请求、生成、字体、渲染检查和人工视觉 QA 状态；
6. 生成四个核心交底书章节的材料定位审核包；
7. 生成 Claim–Evidence 人工审核包；两类候选定位均不作自动语义支撑判断；
8. 计算核心 Artifact SHA-256；
9. 写入 `manifest.json`；
10. 根据质量、Fixture 和 Warning 决定最终状态；
11. 写入阶段结果摘要。

---

# 6. 显式状态编排

## 6.1 编排原则

- 工作流阶段固定且有界；
- 当前不使用 LangGraph 或多 Agent 编排；
- 每个阶段开始前写入 `current_stage`；
- 阶段完成后追加到 `completed_stages`；
- `stage_timings` 记录每次阶段尝试的开始、完成、耗时与结果；
- Resume 只执行尚未完成的阶段；
- 人工选择之外不产生无限等待；
- 外部错误、合同错误和导出错误使用结构化异常与返回码；
- 历史 Legacy Markdown Run 保持只读，不迁移、不重写、不继续 Resume；
- 完成状态必须同时满足基础质量通过和 Claim Validation 通过。

## 6.2 主要逻辑节点

| 节点 | 输入 | 输出 | 失败策略 |
|---|---|---|---|
| Load Case | Case 路径 | Case 元数据、Run 目录、快照 | 输入错误终止 |
| Parse Materials | 快照材料 | manifest、合并文本 | 空材料或解析失败终止 |
| Analyze Patent Points | 合并文本 | 3–5 个候选专利点 | 模型/合同错误终止 |
| Wait for Selection | 候选专利点 | 选择请求 | 返回码 `10` 等待 |
| Accept Selection | 响应 JSON | 唯一选定 ID | 非法选择终止 |
| Plan Queries | 选定点、材料 | 稳定查询列表 | 模型/合同错误终止 |
| Search Prior Art | 查询列表 | 查询级结果、聚合状态 | `failed` 在 `strict` 阻断，在 `flow_first` 降级继续 |
| Analyze Differences | 材料、检索记录 | 差异分析 JSON | 未知记录或法律结论终止 |
| Generate Disclosure | 材料、差异分析 | DisclosureSections | 最多一次定向补全 |
| Basic Content Check | Sections、材料、检索 | 检查报告 | 阻断 Issue 终止 |
| Build Disclosure Evidence Review | Sections、解析材料 | JSON/Markdown 章节定位包 | 只生成候选定位，不自动判定支撑 |
| Build Claim Plan | 差异分析、交底书 | Claim Plan | 特征遗漏或非法类型终止 |
| Draft Claims | Claim Plan、交底书 | Claims JSON/Markdown | Schema 错误终止 |
| Validate Claims | Claims、Plan、材料 | Validation v2 报告 | 客观缺陷阻断，启发式项 Warning |
| Build Claim–Evidence Review | Claims、Plan、差异特征、解析材料 | JSON/Markdown 人工审核包 | 只生成候选定位，不自动判定支撑 |
| Export Results | 已验证资产 | Markdown、DOCX、Manifest | 必需 DOCX 失败返回 `25` |

## 6.3 跨进程恢复

Resume 的恢复依据不是模型记忆或聊天历史，而是 Run 目录：

```text
run.json
inputs/ 快照
parsed/ 解析结果
interrupts/ 人工请求
prior_art/ 查询与结果
artifacts/ 已完成业务资产
logs/ 脱敏导出日志
```

```mermaid
flowchart TD
    A["resume(run_id)"] --> B["安全校验 Run ID"]
    B --> C["读取 run.json"]
    C --> D["校验 inputs/ 快照 Hash"]
    D --> E{"快照一致？"}
    E -- "否" --> F["InputChangedError"]
    E -- "是" --> G["读取 completed_stages"]
    G --> H["跳过已完成阶段"]
    H --> I["从首个未完成阶段继续"]
```

*图 8　恢复机制：Run ID 不能包含路径分隔符或越出 `runs/`；输入快照变化时拒绝继续。*

---

# 7. 工具集与外部依赖

## 7.1 核心工具集

| 工具/组件 | 调用方式 | 作用 | 主要约束 |
|---|---|---|---|
| `DocumentParser` | Python | 统一材料读取 | 不支持 OCR |
| vendored DOCX/PPTX tools | 子进程 | Office 文档转 Markdown | 侧重文本提取 |
| `pypdf` | Python | 文本型 PDF 提取 | 无文本层时失败 |
| `QwenAdapter` | OpenAI-compatible HTTP | 结构化语义生成 | 不记录 Prompt/响应正文 |
| `FakeModelAdapter` | Python | 离线确定性演示 | 不能报告为真实模型成功 |
| vendored CNIPA tool | Python 子进程 | CNIPA Patent Gazette 检索 | 短查询词、外部状态可能不稳定 |
| `FixtureCnipaAdapter` | Python | 显式离线演示 | 记录必须持续标记 Fixture |
| Pydantic | Python | DisclosureSections 严格合同 | 额外字段和非法文本失败 |
| Claim normalizers/validators | Python | 差异、规划、Claims 收口 | 禁止未知来源和法律结论 |
| vendored document exporter | Node/Python | Markdown 转 DOCX | 依赖 Node、Chromium 和字体 |
| Delivery verifier | Python CLI | 检查归档边界与来源 | 不替代业务内容审核 |

## 7.2 Qwen 接口

业务代码只依赖 OpenAI-compatible JSON 输出，不直接耦合厂商 SDK。Adapter 负责：

- Base URL、模型名和 API Key；
- 超时与有限重试；
- `json_object` 响应格式；
- JSON 解析；
- HTTP/认证错误映射；
- 敏感响应正文抑制。

## 7.3 CNIPA 接口

CNIPA 查询词必须是：

- 非空；
- 去除多余空白后的短技术短语；
- 不超过 80 个字符；
- 不包含完整 Case 或完整技术交底材料。

单条查询状态：

```text
success
zero_results
transport_error
timeout
waf_or_verification_error
tool_error
parse_error
```

正式模式不会自动降级到 Fixture。只有显式 Fake 或显式 `--allow-cnipa-fixture-fallback` 演示授权可以使用 Fixture，而且最终状态必须为 Demo 分类。

## 7.4 文档导出依赖

当前 DOCX 路径需要：

- vendored 文档工具；
- 锁定的 Node 依赖；
- Playwright Chromium；
- 可选的配置字体；
- Python DOCX 后处理。

`docx_generated=true` 只表示文件生成成功，不等于跨平台版式一致、渲染检查通过或
人工逐页视觉 QA 通过。当前 `qa-docx` 保持在 Runner 外，分开生成 PDF/逐页 PNG、
自动规则报告和可选的 Hash 绑定 GPT/人工复核记录。

---

# 8. 调用接口

当前交付以 **CLI + Python 内部对象** 为主，不包含 HTTP API。

Bootstrap 将项目安装到仓库内的 `.venv`，但不会激活当前终端。本章中的 `python` 命令假定已经执行 `source .venv/bin/activate`（macOS/Linux）或 `. .\.venv\Scripts\Activate.ps1`（PowerShell）；也可以分别显式使用 `.venv/bin/python` 或 `& .\.venv\Scripts\python.exe`。

## 8.1 安装检查

```bash
python -m patent_agent doctor --fake
python -m patent_agent doctor --skip-qwen
```

`--fake` 验证离线路径；`--skip-qwen` 检查本地依赖但不验证模型配置。

## 8.2 启动离线 Demo

```bash
python -m patent_agent run \
  --fake \
  --case demo_cases/fictional_adaptive_cache
```

预期返回码为 `10`，表示等待人工选择。

## 8.3 Resume

```bash
python -m patent_agent resume \
  --run-id <run_id> \
  --response demo_cases/fictional_adaptive_cache/patent_point_selection_response.example.json
```

Fake 模式会持久化在 Run State 中，因此 Resume 不需要再次传入 `--fake`。

## 8.4 真实 Case

```bash
python -m patent_agent doctor
python -m patent_agent run --case local_cases/my_case
python -m patent_agent resume \
  --run-id <run_id> \
  --response local_cases/my_case/selection.json
```

正式运行不要默认添加 `--allow-cnipa-fixture-fallback`。

## 8.5 修订复验

```bash
python -m patent_agent prepare-revision \
  --run-id <completed_parent_run_id>
```

该命令在被忽略的 `outputs/revisions/` 中生成可编辑 Artifact、集中问题摘要、
Claim–Evidence 定位表、工作区 Hash 和完整复验命令。

```bash
python -m patent_agent revalidate \
  --run-id <completed_parent_run_id> \
  --claims <revised_claims.json>
```

该路径创建独立修订 Run，不修改父 Run，也不调用 Qwen/CNIPA。输入快照、
CNIPA 证据一致性和父 Manifest Hash 必须全部通过；修订 Artifact 的父/新 Hash
与外部证据复用血缘写入新 Manifest。

## 8.6 外部审核记录

```bash
python -m patent_agent record-review \
  --run-id <final_run_id> \
  --review <claim_evidence_decision.json>
```

命令校验输入与 Claims Hash、全部 feature 覆盖和 PASS/REWORK 一致性，在
`outputs/reviews/` 生成不修改 Run 的独立审核记录。审核主体类型是提交者声明，
不表示 Agent 已验证专业资质，也不构成法律意见。

## 8.7 状态查询

```bash
python -m patent_agent status --run-id <run_id>
```

状态输出包含当前阶段、完成阶段、待办动作、检索模式、检索状态、警告和核心 Artifact 路径。

## 8.8 外部能力 Smoke

```bash
python -m patent_agent smoke-qwen --env-file .env
python -m patent_agent smoke-cnipa --query "专利文书生成"
```

Smoke 只验证最小真实调用。CNIPA `zero_results` 属于诚实的查询完成状态，但不表示现有技术不存在。

## 8.9 CNIPA Recall@K 种子基准

```bash
python -m patent_agent benchmark-cnipa --fixture --top-k 3
python -m patent_agent benchmark-cnipa \
  --live \
  --strategy baseline \
  --top-k 3
```

Fixture 模式只验证 Recall 计算合同；真实模式逐条调用 vendored CNIPA，并把
查询状态、Top-K 记录、耗时和输入 Hash 保存到被忽略的 `outputs/`。当前种子集
只有 3 个公开主题、5 件已知相关专利，不能支持完整查新或法律结论。详细证据见
[`CNIPA_RECALL_BENCHMARK.md`](CNIPA_RECALL_BENCHMARK.md)。

## 8.10 CLI 返回码

| 返回码 | 含义 |
|---:|---|
| `0` | 成功 |
| `10` | 正常等待人工专利点选择 |
| `20` | 配置、Case、Run ID 或输入快照错误 |
| `21` | Qwen/模型错误 |
| `22` | 解析或结构化合同错误 |
| `23` | 阻断性专利检索错误 |
| `24` | 阻断性基础质量错误 |
| `25` | 必需 DOCX 导出错误 |
| `70` | 内部错误 |

实际参数以以下命令为准：

```bash
python -m patent_agent --help
python -m patent_agent run --help
python -m patent_agent resume --help
python -m patent_agent revalidate --help
python -m patent_agent prepare-revision --help
python -m patent_agent record-review --help
python -m patent_agent benchmark-cnipa --help
```

---

# 9. 输出设计

## 9.1 Run 目录

```text
runs/<run_id>/
├── run.json
├── phase_result.md
├── inputs/
├── parsed/
│   ├── manifest.json
│   └── materials.md
├── interrupts/
│   └── patent_point_selection_request.json
├── prior_art/
│   ├── queries.json
│   ├── query_results.json
│   └── prior_art.json
├── artifacts/
│   ├── difference_analysis.json
│   ├── disclosure_preview.json
│   ├── disclosure_sections.json
│   ├── disclosure.md
│   ├── disclosure.docx
│   ├── basic_disclosure_content_check.json
│   ├── claim_plan.json
│   ├── claims.json
│   ├── claims.md
│   ├── claim_validation.json
│   ├── claim_evidence_review.json
│   ├── claim_evidence_review.md
│   └── manifest.json
└── logs/
    └── document_export.log
```

部分文件只在对应阶段或成功条件满足时存在。

## 9.2 技术交底书

`disclosure_sections.json` 是主业务资产。程序按以下顺序派生 Markdown：

1. 发明名称；
2. 技术领域；
3. 背景技术；
4. 要解决的技术问题；
5. 技术方案；
6. 有益效果；
7. 附图说明；
8. 具体实施方式。

检索为零结果、部分完成或 Fixture 时，Markdown 顶部必须包含相应限制说明。

## 9.3 差异分析

`difference_analysis.json` 主要包含：

| 字段 | 内容 |
|---|---|
| `analysis_status` | comparison 是否完成或无可比较记录 |
| `analysis_scope` | 选定专利点、检索模式、检索状态和限制 |
| `target_features` | 来自本方案材料的目标技术特征 |
| `comparisons` | 与当前返回专利记录的逐特征比较 |
| `candidate_distinguishing_features` | 当前比较范围内的候选区别特征 |
| `claim_drafting_candidates` | 无可比较记录时仅来自本方案的保护候选 |
| `limitations` | 检索与结论边界 |

## 9.4 Claim Plan 与 Claims

`claim_plan.json` 面向后续起草，`claims.json` 是结构化权利要求草案，`claims.md` 面向人工阅读。

支持的规划类型：

```text
method
system
device
storage_medium
program_product
```

支持的 Claim 角色包括独立项和从属项。具体生成哪些类型由当前材料和规划决定，不保证每次生成全部类型。

## 9.5 Claim Validation

`claim_validation_v2` 的确定性检查包括：

- 权利要求编号连续性和唯一性；
- 从属项父项存在且在先；
- 依赖循环；
- 空正文；
- 正文显式起始编号是否与 `claim_number` 一致；未显式编号时由渲染器确定性补齐；
- 从属项是否增加进一步限定特征；
- 正文引用编号是否与 `depends_on` 完全一致；
- 正文保护主题是否与 `claim_type` 一致；
- 从属项是否清楚写出相对引用项的新增限定；
- Claim 类型与规划一致；
- 规划必要特征和候选区别特征覆盖；
- 未由当前检索记录支持的公开号或链接；
- 确定的新颖性、创造性、授权、侵权等结论；
- 无来源定量结果。

含混、示例或偏好用语，可能不清楚的“该…”在先基础，以及 feature 元数据与正文
词面对应较弱，只形成审核 Warning，不执行启发式失败关闭。

它不等于专业法律审查，也不覆盖完整的 Claim Element–Evidence 语义支撑矩阵、
保护范围最终取舍或新颖性/创造性判断。

## 9.6 Manifest 与 DOCX 状态

```mermaid
flowchart LR
    A["已验证 JSON"] --> B["Markdown"]
    B --> C["DOCX 尝试"]
    A --> D["SHA-256"]
    B --> D
    C --> D
    D --> E["manifest.json"]
    E --> F["final / demo / fixture_based / quality_warning"]
```

*图 9　Artifact 组装：Manifest 同时记录来源分类、检索限制、核心 Hash 和 DOCX 的多个独立状态。*

DOCX 状态必须分开理解：

- `docx_requested`：本次是否请求导出；
- `docx_required`：失败是否阻断；
- `docx_generated`：文件是否生成；
- `configured_font` / `effective_font` / `font_fallback_used`：配置字体、实际写入字体和是否使用本机 CJK 回退；
- `configured_font_available`：配置字体是否可用；
- `render_check_status`：渲染检查是否执行；
- `visual_qa_status`：人工视觉 QA 是否执行。

Run Manifest 仍记录 Run 内状态；独立 `qa-docx` 不回写不可变 Run，而是在被忽略的
`outputs/docx_qa/` 生成单独报告。

---

# 10. 人工选择与运行交互

## 10.1 已实现能力

- 查看候选专利点；
- 人工选择且只选择一个候选；
- 通过新进程恢复同一个 Run；
- 原 Case 被移动或删除后仍使用快照恢复；
- 快照被修改时拒绝恢复；
- 查看当前阶段和待办动作；
- 外部查询中断后跳过已完成查询；
- 已完成 Run 重复 Resume 时幂等返回；
- 失败时保留已生成 Artifact 和结构化错误。

## 10.2 典型人工流程

```text
1. 执行 run
2. 收到返回码 10 和 run_id
3. 打开 patent_point_selection_request.json
4. 对照原始材料审阅候选专利点
5. 写入只含一个 selected_id 的响应
6. 执行 resume
7. 查看 status、差异分析、交底书和 Claim Plan
8. 由专利专业人员审阅 Claims 和限制
```

## 10.3 当前限制

当前交互不是聊天产品：

- 没有 Web 页面；
- 没有持久化 conversation history；
- 不支持在同一 Run 内自由多轮改写；
- 不支持在 UI 中逐项接受或编辑 Claim；
- 不自动把人工批注回写为新版本；
- 不提供团队协作、权限或审计后台；
- 不负责正式申请提交。

---

# 11. 可靠性设计

## 11.1 错误分类

系统主要错误类型：

```text
ConfigurationError
ModelError
ParseError
DisclosureSemanticContractError
DisclosureSectionRecoveryError
SearchError
ExportError
InputChangedError
InternalError
```

## 11.2 多层可靠性机制

| 风险 | 机制 |
|---|---|
| 空材料进入模型 | 有效字符质量门禁 |
| 原 Case 变化影响 Resume | Run 内快照与 Hash 校验 |
| 非法 Run ID 路径逃逸 | 单目录名、解析后父目录和符号链接边界检查 |
| 模型输出非 JSON | `strict` 失败关闭；`flow_first` 记录 best-effort 并使用阶段最小结构 |
| 交底书缺章节 | Pydantic 必填字段 + 最多一次定向补全 |
| 模型覆盖已有章节 | 确定性合并保护非空字段 |
| 模型输出自由 Markdown 结构漂移 | 新 Run 只接受 DisclosureSections JSON |
| 编造专利公开号或链接 | 只允许当前检索记录中的来源 Token |
| 零结果被写成“无现有技术” | 检索状态语义和禁止结论规则 |
| Fixture 冒充真实检索 | 显式授权、来源标签、最终 Demo 分类 |
| 部分查询失败后重复调用 | 查询级持久化和 Resume 去重 |
| 无来源定量效果 | 材料对照与定量事实检查 |
| Claims 编号或依赖错误 | 确定性 Claim Validation |
| DOCX 生成被误报为视觉通过 | 生成、字体、渲染和视觉 QA 分状态 |
| 密钥或完整 Prompt 进入日志 | Adapter 抑制鉴权头、正文和敏感响应 |
| 交付包混入本地数据 | Repository/Delivery verifier 和禁止目录扫描 |

## 11.3 检索结论边界

```mermaid
flowchart TD
    A["查询结果"] --> B{"存在当前返回记录？"}
    B -- "是" --> C["只与这些记录逐特征比较"]
    B -- "否" --> D["不生成现有技术披露判断"]
    C --> E{"查询是否部分失败？"}
    E -- "是" --> F["保留 partial limitation"]
    E -- "否" --> G["保留本次检索范围 limitation"]
    D --> H["仅保留本方案 Claim drafting candidates"]
    F --> I["禁止新颖性/创造性/授权结论"]
    G --> I
    H --> I
```

*图 10　检索可靠性收口：系统能比较“当前返回记录”，不能证明“所有现有技术”。*

## 11.4 确定性优先

可靠性处理优先顺序：

```text
输入和状态合同
→ Pydantic / JSON Schema 形态检查
→ 当前来源集合约束
→ 确定性业务规则
→ 固定 Markdown 渲染
→ Artifact Hash 与分类
```

当前不采用多模型 Judge、无限自反思、自动联网补证或多 Agent 协商。

---

# 12. 状态、失败与恢复

## 12.1 运行状态

逻辑状态：

```text
running
→ waiting_for_patent_point_selection
→ running
→ completed
  / completed_with_warnings
  / demo_completed_with_fixture
  / failed
```

历史兼容状态还可能包含 `quality_gate_failed`。

### 完成状态语义

| 状态 | 含义 |
|---|---|
| `completed` | 质量与 Claim Validation 通过，真实模式，无 Warning |
| `completed_with_warnings` | 核心质量通过，但存在检索或导出等 Warning |
| `demo_completed_with_fixture` | 流程通过但使用 Fake/Fixture，只能证明演示闭环 |
| `failed` | 触及共同硬边界、`strict` 合同失败或 best-effort 最终校验仍失败 |

## 12.2 失败策略

1. Case 或配置错误：不创建虚假完成结果；
2. 解析材料不足：模型调用前停止；
3. 人工选择合同错误：停止并保留 Run 状态；候选生成合同错误在 `flow_first` 可形成一个最小候选；
4. 全部 CNIPA 查询失败且无正常完成：`strict` 阻断；`flow_first` 保存真实失败并以无可比较记录继续；
5. 零结果或部分失败：允许带限制继续；
6. DisclosureSections 缺字段：最多补全一次；`strict` 仍缺则失败，`flow_first` 保留有效字段并补齐最小章节；
7. 基础内容检查失败：不进入成功导出状态；
8. Claim Validation 失败：`strict` 保存 Issue 报告并停止；`flow_first` 保存首次报告、确定性重建并再校验一次；
9. 可选 DOCX 失败：Markdown 可带 Warning 完成；
10. 必需 DOCX 失败：返回码 `25`；
11. 快照改变：拒绝 Resume，要求新建 Run；
12. 历史 Legacy Run：只允许 `status` 查看。

完整模式对比、best-effort 证据字段和待优化项见 [`WORKFLOW_MODES.md`](WORKFLOW_MODES.md)。

## 12.3 外部失败与 Fixture

Fixture 路径的唯一目的，是在无网络或无真实凭据时验证本地工作流。它不能证明：

- Qwen 真实服务可用；
- CNIPA 真实检索成功；
- 当前技术具有新颖性或创造性；
- 交底书达到正式申请质量；
- 权利要求具备适当保护范围。

---

# 13. 验收与冻结基线

当前设计说明书对应冻结版本 `1.0.2`。仓库状态文件记录的代表性验收证据：

| 验证项 | 结果 |
|---|---:|
| 当前开发源码自动化测试 | `134/134 PASS` |
| Windows 11 + CPython 3.13.3 自动化测试 | `106/106 PASS` |
| compileall | PASS |
| Repository verifier | PASS |
| 干净源码包 Delivery verifier | PASS |
| `doctor --fake` | PASS |
| V1.0 基线 Python 3.12 干净环境测试 | `77/77 PASS` |
| V1.0 基线 Python 3.13 干净交付目录测试 | `77/77 PASS` |
| Fake 人工中断与跨进程 Resume | PASS |
| Fake 最终状态 | `demo_completed_with_fixture` |
| 结构化交底书 | 完整 |
| Claim Validation | 通过，0 Issue |
| Fake `strict` + 无外部调用修订复验 | PASS；父 Run 不变，复用 Hash 完整 |
| DOCX 独立逐页 QA | 2/2 页自动检查与 GPT 视觉复核 PASS；当前渲染组合 |
| 真实 `flow_first` 端到端 Run | `completed_with_warnings`，真实 Qwen/CNIPA，无 Fixture |
| 真实 CNIPA 聚合 | `partial_with_records`，7 条可比较记录并保留部分失败限制 |
| 真实 Run Claims | 5 项，最终 Claim Validation 0 Issue |
| 真实 `strict` 端到端验收 | 单个脱敏业务 Case 通过自动 Gate、Artifact 与人工材料支撑复核 |
| `strict` 小规模稳定性确认 | 项目级 `3/3 PASS`；其中两个修订 Case 的独立 GPT 复核由项目所有者接受为等效确认 |

冻结版已验证 Apple Silicon macOS，Python `3.12`、`3.13`、`3.14`。当前源码树另在 Windows 11 + 原生 CPython 3.13.3 完成 PowerShell Bootstrap、Doctor、Mermaid PNG smoke、完整 Fake 中断/Resume 和一次真实 `flow_first` 端到端验收；当前章节材料定位与 Claims 专业质量门禁改进后的 121 项测试、Fake `flow_first`/`strict`、无外部调用修订复验和独立审核记录回归在 Apple Silicon macOS 上通过。Linux 与 Windows Python 3.12/3.14 尚未完成当前源码树矩阵。

当前发布状态：

```text
PUBLIC_V1_0_2_RELEASED_THREE_CASE_PROJECT_GATE_PASS_OWNER_ACCEPTED_GPT_REVIEW
```

冻结后如发现问题，采用：

```text
失败样本
→ 明确错误分类
→ 聚焦回归测试
→ 最小通用修复
→ 完整测试与 verifier
→ 独立本地 commit
```

不以反复真实查询或扩大产品范围代替问题定位。

---

# 14. 安全与运行边界

- `.env` 和 API Key 只存放在被忽略的本地文件或进程环境；
- 不打印或记录 Authorization Header；
- 不记录完整 Prompt、请求正文、响应正文或完整技术材料；
- CNIPA 只接收短技术查询词，不接收完整 Case；
- `runs/`、`outputs/`、`local_cases/`、日志和真实材料不进入 Git；
- `.venv/`、`node_modules/` 和浏览器缓存不进入交付归档；
- Run ID 必须是 `runs/` 下的安全单目录名；
- Artifact Manifest 记录真实/Fixture 分类和 SHA-256；
- Delivery verifier 检查禁止目录、明显密钥、绝对路径、来源记录和核心合同；
- 用户材料只在当前本地任务范围内处理；
- Agent 不自动上传、发布、部署或提交专利申请；
- 所有交底书和权利要求草案都需要专业审核。

---

# 15. 后续扩展建议

以下内容应作为新版本或独立阶段，不继续修改 `1.0.2` 冻结核心：

1. Claim Element–Evidence 权利要求—材料/说明书支撑矩阵；
2. 术语一致性、引用一致性和先行基础检查；
3. 充分公开与保护范围的深层语义辅助审查；
4. 专利代理人批注、修订记录和版本比较；
5. 多套宽窄保护方案与人工选择；
6. 权利要求 DOCX、附图编号联动和逐页视觉 QA；
7. 更强 PDF、复杂表格、图片、图表和 OCR；
8. 第二检索源及跨源去重，但不得静默替代 CNIPA；
9. 将已完成的公开 Recall@3 种子基准扩展到更多领域、独立专业标注和可验证
   IPC/CPC 字段检索；
10. 补齐原生 Windows Python 3.12/3.14、字体与 Office/WPS 组合验收；
11. 在明确授权后接入用户现有本地解析服务；
12. 审查意见答复和特定法域工作流；
13. 在核心合同稳定后再评估 Web 工作台、数据库和多人协作。

扩展时应继续复用：

```text
Case Snapshot
Run State
Search Query Result
PriorArtRecord
Difference Analysis
DisclosureSections
Claim Plan
Claims
Claim Validation
Artifact Manifest
```

任何外部能力都必须保留 Fake 或 Fixture 测试路径，并持续区分演示成功与真实外部成功。

---

# 16. 产品与界面模式参考

本节只用于未来产品设计，不代表当前已实现前端、在线检索或第三方集成。

## 16.1 Google Patents：字段化与分类检索

[Google Patents Advanced Search](https://patents.google.com/advanced) 支持按标题、摘要、权利要求、全文和 CPC 等字段组织检索。未来界面可借鉴“结构化检索条件 + 可回看查询式”的模式，但当前核心仍使用 vendored CNIPA 工具。

## 16.2 WIPO PATENTSCOPE：多条件检索与结果回看

[WIPO PATENTSCOPE](https://www.wipo.int/en/web/patentscope/) 提供关键词、IPC、号码等多种检索条件和专利文献访问。未来如增加第二检索源，应保留来源、查询式、检索时间、状态和覆盖限制，不能只展示模型摘要。

## 16.3 Patsnap Eureka：检索、比较与撰写工作台

[Patsnap Eureka](https://eureka.patsnap.com/ip-landing) 展示了从技术材料、专利检索、特征比较到撰写的连续工作流。可借鉴的不是“全自动完成”表述，而是将来源材料、检索证据、比较表、交底书和 Claims 分区呈现。

## 16.4 未来本项目可借鉴的交互模式

- 左侧显示 Case 材料与输入快照；
- 中间显示当前阶段、候选专利点和人工决策；
- 右侧显示检索证据、限制和生成结果；
- 每个差异判断可回跳当前专利记录；
- Claim Plan、Claims 和材料支撑分层展示；
- Fixture、零结果和部分失败使用醒目标记；
- 每次人工修改形成新版本，不覆盖原始 Artifact；
- 导出前集中展示专业审核清单；
- UI 不隐藏 CLI 和结构化 JSON 中的真实状态。

---

# 附录 A：CLI 快速索引

下表中的 `python` 同样指已激活 `.venv` 后的解释器；未激活时使用第 8 章列出的显式虚拟环境路径。

| 场景 | 入口 |
|---|---|
| 查看全部命令 | `python -m patent_agent --help` |
| 离线依赖检查 | `python -m patent_agent doctor --fake` |
| 跳过 Qwen 检查 | `python -m patent_agent doctor --skip-qwen` |
| 启动 Fake Demo | `python -m patent_agent run --fake --case demo_cases/fictional_adaptive_cache` |
| 启动真实 Case | `python -m patent_agent run --case local_cases/my_case` |
| 查看 Run | `python -m patent_agent status --run-id <run_id>` |
| 提交人工选择 | `python -m patent_agent resume --run-id <run_id> --response <file>` |
| Qwen Smoke | `python -m patent_agent smoke-qwen --env-file .env` |
| CNIPA Smoke | `python -m patent_agent smoke-cnipa --query "专利文书生成"` |
| 离线 CNIPA 召回合同 | `python -m patent_agent benchmark-cnipa --fixture --top-k 3` |
| 真实 CNIPA baseline | `python -m patent_agent benchmark-cnipa --live --strategy baseline --top-k 3` |
| 一键 Fake Demo | `./scripts/run_demo.sh` |
| 仓库校验 | `python scripts/verify_repository.py` |
| 交付校验 | `python scripts/verify_delivery.py <archive-or-root>` |

---

# 附录 B：代码与合同索引

| 职责 | 位置 |
|---|---|
| CLI | `patent_agent/cli.py` |
| 主编排与 Run 状态 | `patent_agent/runner.py` |
| Qwen Adapter | `patent_agent/adapters/qwen.py` |
| CNIPA Adapter | `patent_agent/adapters/cnipa.py` |
| CNIPA 召回基准 | `patent_agent/cnipa_benchmark.py`、`benchmarks/cnipa_recall_v1.json` |
| 文档解析 | `patent_agent/adapters/documents.py` |
| Fake Adapter | `patent_agent/adapters/fake.py` |
| 结构化交底书 | `patent_agent/disclosure.py` |
| 差异分析与 Claim 工作流 | `patent_agent/claim_workflow.py` |
| 定量事实检查 | `patent_agent/quality.py` |
| Markdown/DOCX 导出 | `patent_agent/exporter.py` |
| 配置 | `patent_agent/config.py` |
| 环境诊断 | `patent_agent/doctor.py` |
| 错误与返回码 | `patent_agent/errors.py` |
| 项目状态 | `docs/PROJECT_STATUS.md` |
| 快速开始 | `QUICK_START.md` |
| 独立交付 | `docs/DELIVERY_GUIDE.md` |
| 未来改进 | `docs/FUTURE_IMPROVEMENTS.md` |
| CNIPA Recall@3 证据 | `docs/CNIPA_RECALL_BENCHMARK.md` |

---

# 附录 C：专业审核清单

Agent 完成后，建议至少由专业人员确认：

1. 发明名称与实际保护主题一致；
2. 技术领域没有过宽或过窄；
3. 背景技术没有把本方案特征误写为现有技术；
4. 技术问题与技术方案形成对应关系；
5. 有益效果具有材料依据，未把示例参数写成实测结论；
6. 实施方式能够支持拟保护的必要特征；
7. 独立权利要求包含解决技术问题所需的必要技术特征；
8. 从属权利要求确实增加进一步限定；
9. 术语在交底书、Claim Plan 和 Claims 中一致；
10. 当前检索记录、零结果和部分失败限制均被正确理解；
11. 未将 Fixture 或模型推断当作真实检索证据；
12. 是否需要补充附图、实施例、参数范围和替代方案；
13. 是否需要按目标法域重构说明书和权利要求；
14. 最终文本是否需要专利代理人进一步修改后再提交。
