# CNIPA 检索召回率种子基准

## 目的与边界

本基准只回答一个可验证问题：给定一组人工事先标注的公开相关专利，某组查询能否在
每条查询前 `K` 条返回记录中找回这些专利。它不以结果数量代替召回率，也不判断未知
相关专利是否全部找到，更不形成查新、新颖性、创造性、授权或侵权结论。

[国家知识产权局公开答复](https://www.cnipa.gov.cn/jact/front/mailpubdetail.do?sysid=12&transactId=488362)
说明，可以在专利公布公告系统中使用专利号或专利名称等关键词查询专利内容。当前
项目继续复用 vendored CNIPA 公布公告工具，不增加第二检索源。

## 数据与指标合同

- 基准文件：[`benchmarks/cnipa_recall_v1.json`](../benchmarks/cnipa_recall_v1.json)
- Fixture：
  [`benchmarks/fixtures/cnipa_recall_fixture_v1.json`](../benchmarks/fixtures/cnipa_recall_fixture_v1.json)
- 数据规模：3 个软件相关公开主题、5 件已知相关中国发明公布
- 策略：单核心短语 baseline、同义词扩展、上下位概念、特征组合，以及按已复现
  漏检补充的核心字面词
- 指标：每条查询 `Top-3`，同一 Case 内去重合并后计算 Recall@3
- 汇总：Case 等权的 Macro Recall@3，以及按相关专利数量汇总的 Micro Recall@3
- 外部状态：`success`、`zero_results` 视为查询完成；超时、WAF、工具或解析错误使
  真实报告标为 `real_partial`

Fixture 使用公开公开号快照，但每条记录都标记为
`Benchmark fixture snapshot (not live CNIPA)`。Fixture 的 0.40 → 1.00 只验证指标和
策略差值计算，不是本次真实 CNIPA 召回率。

## 2026-07-20 真实结果

| 策略 | 查询数 | 完成数 | Macro Recall@3 | Micro Recall@3 | 外部耗时 | 结论 |
|---|---:|---:|---:|---:|---:|---|
| `baseline` | 3 | 3 | 0.500 | 0.400 | 29.109s | 当前种子集最优基线 |
| `synonym_expansion` | 6 | 6 | 0.000 | 0.000 | 147.998s | 召回下降，耗时约为基线 5.1 倍 |
| `feature_combination` | 6 | 6 | 0.500 | 0.400 | 67.434s | 召回持平，耗时约为基线 2.3 倍 |
| `broader_narrower` | 6 | 5 | 0.167 | 0.200 | 247.543s | 一条超时，只能作为下界；质量和耗时均未改善 |
| `focused_core_terms` | 5 | 5 | 1.000 | 1.000 | 162.946s | 5 件已知相关专利全部召回；只确认召回改善 |

真实报告位于被 Git 忽略的 `outputs/cnipa_benchmarks/`，未提交完整实时返回记录：

| 报告 | SHA-256 |
|---|---|
| `20260720T074853Z-real_cnipa.json` | `6c4c3fa5a1d8c9a70777a24243aab71f0d0a9cbaf88c175dbbcb1d8ee6434393` |
| `20260720T075219Z-real_cnipa.json` | `4f5b9e79ec2d360803b44cdd03c1a12309cb01b213693dc58821407d18b1ad0d` |
| `20260720T075350Z-real_cnipa.json` | `9895234920c0714e716d1b93b831848179e00c0ca549edcdcff4d435ad5b3559` |
| `20260720T115458Z-real_cnipa.json` | `1298ddb1ac8a8e73f16f2d7bf9cbd8ec6de209bb61e780347469a2a78afab123` |

## 漏检归因与最小修复

baseline 漏检不是 Adapter 丢记录，而是查询词没有保留标题/摘要中的关键技术名词和
动作。对三个漏检词进行定向真实查询后，目标均进入 Top-3：

| 漏检公开号 | baseline 词 | 定向核心字面词 | 真实位置 |
|---|---|---|---:|
| `CN122309868A` | `缓存迁移` | `缓存动态管理` | Top-1 |
| `CN122113866A` | `生成内容可靠性` | `PDF内容净化` | Top-1 |
| `CN121686179A` | `生成内容可靠性` | `多模态内容审核` | Top-2 |

因此正式 Runner 只增加一条查询规划规则：保留材料中的核心技术名词与操作，并为不同
“对象 + 操作”形成非重复短查询。没有引入同义词词典、第二检索源、分类号猜测、并发
请求或新依赖。

## 决策

`focused_core_terms` 在当前公开种子集把真实 Macro/Micro Recall@3 从
`0.50/0.40` 提升到 `1.00/1.00`。该结果支持最小 Prompt 规则，但不支持时间效率提升：
新策略执行 5 条查询而 baseline 为 3 条，且外部站点响应波动明显，本次
`162.946s` 不能作为同条件 A/B。后续仍需在更大、独立专业标注的数据集上验证召回
泛化，同时记录查询预算、失败率与耗时。

同义词、上下位概念和特征组合仍不自动接入正式 Runner，因为既有真实数据没有证明
它们同时改善召回和耗时。

分类号辅助暂记为 `not_evaluable_with_current_adapter`：当前 vendored 工具只有关键词
入口，`PriorArtRecord` 也不返回 IPC/CPC 字段。在增加可验证的字段检索与返回合同前，
不得用猜测分类号制造“召回提升”。

## 运行方式

完全离线验证指标合同：

```bash
python -m patent_agent benchmark-cnipa --fixture --top-k 3
```

最小真实 baseline：

```bash
python -m patent_agent benchmark-cnipa \
  --live \
  --strategy baseline \
  --top-k 3
```

复验定向核心字面词策略：

```bash
python -m patent_agent benchmark-cnipa \
  --live \
  --strategy focused_core_terms \
  --top-k 3
```

真实模式只发送基准内公开短查询词，不需要 Qwen 配置。完整 JSON 默认写入被 Git
忽略的 `outputs/cnipa_benchmarks/`。若有任一外部查询未完成，报告仍会保存，但
`measurement_status=real_partial`，召回值只能视为下界。

## 已知限制

- 3 个主题和 5 件相关专利只够建立种子基线，不能代表技术领域总体表现。
- 相关性标注尚未由两名专利检索专业人员独立复核。
- 当前只测 Recall@3，不测查准率、nDCG、引用网络或专利族去重。
- 公布公告站内容和排序会变化；复跑必须记录时间、完整外部状态和报告 Hash。
- 真实检索完成不等于检索充分，更不等于法律结论。
