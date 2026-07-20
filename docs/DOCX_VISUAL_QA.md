# DOCX 视觉 QA

## 目标与边界

`qa-docx` 是 Runner 外的独立验收命令。它只读取现有 DOCX，使用
LibreOffice 和 Poppler 生成 PDF/逐页 PNG，不调用 Qwen、CNIPA，也不修改原 Run。

它解决的是“DOCX 能打开但渲染不可读或版式异常”的工程质量问题，不检查专利语言、
材料支撑、新颖性、创造性、授权可能性或其它法律问题。

## 自动检查

```bash
python -m patent_agent qa-docx \
  --docx runs/<run_id>/artifacts/disclosure.docx
```

默认输出到被 Git 忽略的 `outputs/docx_qa/<timestamp>-<docx_hash>/`：

- `rendered.pdf`
- `page-1.png`、`page-2.png`……
- `report.json`

即使显式传入 `--output-dir`，目录也必须位于配置的 `outputs_dir` 内，避免把逐页
图片、复核内容或技术材料误写入可跟踪源码目录。

`report.json` 分开记录：

- `render_check_status`：LibreOffice 是否生成 PDF、Poppler 是否生成逐页 PNG；
- `automated_layout_status`：DOCX CRC/打开、页数一致、无空白页、无页边溢出、
  中文文本保留率和中文字体证据是否通过；
- `visual_qa_status`：是否有逐页 GPT/人工视觉复核。

自动规则通过但没有逐页复核时，整体状态为 `manual_review_required`。这不是失败，
也不能写成视觉 QA 已通过。

## 逐页复核合同

复核 JSON 必须绑定当前 DOCX SHA-256，并按顺序恰好覆盖每一页：

```json
{
  "schema_version": "docx_visual_review_v1",
  "reviewer_type": "gpt_visual",
  "docx_sha256": "<64 hex>",
  "overall_verdict": "pass",
  "pages": [
    {
      "page_number": 1,
      "verdict": "pass",
      "issues": []
    }
  ],
  "notes": "逐页检查中文可读性、标题、裁切、空白页和异常断裂。"
}
```

审核主体只允许：

- `gpt_visual`：GPT 实际看过全部页面；
- `human_visual`：普通人工实际看过全部页面。

`overall_verdict` 必须与逐页结论一致。任一页为 `rework` 时整体必须为 `rework`，
命令返回质量错误状态码；Hash 不一致、缺页、重复页或结论冲突会拒绝记录。

```bash
python -m patent_agent qa-docx \
  --docx runs/<run_id>/artifacts/disclosure.docx \
  --review /path/to/docx_visual_review.json
```

复核通过后，报告才会同时得到：

```text
render_check_status=passed
automated_layout_status=passed
visual_qa_status=passed
status=passed
```

## 字体处理

新生成 DOCX 仍优先使用配置的 `PATENT_AGENT_DOCX_FONT`。若该字体未安装，导出器只在
本机已安装字体中选择一个 CJK 回退，并在新 Run Manifest 记录
`configured_font`、`effective_font` 和 `font_fallback_used`；不会下载、安装或把字体
文件放入仓库。

当前 macOS 实测中，配置的 `Noto Sans CJK SC` 不存在，导出器选择已安装的
`PingFang SC`。独立 QA 还会验证最终 PDF 确有中文字体证据，避免“文件生成成功但
中文全为方框”的误通过。

## 当前验证

2026-07-20 对 Fake `strict` Run `20260720162509-841ec752` 的脱敏 Fictional
DOCX 完成 2 页真实渲染：

- DOCX SHA-256：
  `03687789f4b9441b5c4d35956ced10a48dc71ee4126fa1bd3fdd5b2b481147c8`；
- 中文字符保留 `657/657`；
- PDF/PNG 页数 `2/2`；
- 空白页 `0`；
- 页边溢出 `0`；
- 自动检查全部通过；
- GPT 逐页检查 2/2 页通过，最终 `visual_qa_status=passed`。

该证据只覆盖当前 macOS + LibreOffice/Poppler 渲染组合。Microsoft Word、WPS 和
Windows 的跨平台视觉一致性仍需独立平台矩阵，不能由本次结果外推。
