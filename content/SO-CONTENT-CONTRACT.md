# SO 语义驱动内容规范 v0.1

日期：2026-12-15。状态：内容重做的验收合同；还没开始逐篇重写。

## 0. 先承认现状

当前 12 篇 Field Guide 只是“把 38 条 Q&A 复述成文章 + 商品卡片”。它不是 SO v3 第 ⑤ 步的“内容生产”。

| 检查 | 现状 |
|---|---|
| 12 篇里的对比表 | 0 张 |
| 逐题专业引用 | 0；所有文章共用同一组 6 条安全链接 |
| SO 判断句 claim 绑定 | 0 / 248 |
| Evidence coverage | 0% |
| SO 3_语义_claim | 332 条、22 个问题；和 38 个页面问题只有 10 个题面完全一致 |
| SO 场景语义明细 | 6,586 条、157 个来源问题；覆盖 38 个页面问题中的 30 个，8 个完全没有 |

所以问题不是“措辞生硬”，而是我们做了 SEO 文章，没做 SO 的 DecisionRule/index 内容单元。

## 1. SO 算法到底怎么指导内容

依据：SO/docs/algorithm/SO-ALGORITHM-v3.md 第 6、8 节，以及 docs/flow-v2/SO-FLOW-v2.md 第 2 节。

### 1.1 四层语义，不是一句答案

事实层（实体、属性、数值、单位、来源）→ 决策层（条件、选项、理由、例外）→ 因果层（原因、机制）→ 衍生层（做完后出现的问题）。

### 1.2 DecisionRule 的固定结构

option（选项）、conditions（字段 + 比较符 + 数值 + 单位）、unless（例外）、rationale（理由）、evidence（source URL + 原文 quote + 时间）、confidence。

条件必须是 True / False / Unknown 三值：缺字段是 Unknown，不能当成 False。文里要写“取决于什么”，而不是硬下结论。判断句没有 quote 就丢弃。

### 1.3 先过 G2/G3 才允许写“选哪个”

G2：至少 2 个选项，或 1 个条件分支。G3：至少 1 条可追溯事实（规格、实测、说明书、官方页）。没有证据只能写“怎么判断”，不能写“选哪个”。

### 1.4 内容单元按 AnswerForm 拆，不是 1 个题 = 1 篇文章

ContentUnit = Episode × Stage × AnswerForm × EvidenceSet。

同一个 Episode（比如“劈柴机怎么选”）的指南、对比表、计算器是不同资产，不能互相替代。决策指南 + 对比表 + 选型工具 + 安全清单 + 维护 FAQ，才是一个主题簇。

### 1.5 写作顺序

结论 → 成立条件 → 依据 → 例外；逐句绑 evidence。写完再反推“条件变化/反向/二阶”的新问题，反推回来的问题还得再走采集和语义抽取，不能自问自答、自证需求。

## 2. 每篇必须有的模块（验收线）

1. **选型边界**：明确写“本文适用于什么尺寸 / 什么工况”；超出边界要明确说“不适合”。
2. **条件决策表**：至少 2 条 C→O→R→E 规则（条件 → 选项 → 理由 → 证据 id），含 unless 和 Unknown。
3. **尺寸 / 规格对比表**：至少 3 个候选，列实测规格 + 价格；每个数字必须有 catalog 字段或出处。
4. **为什么选这个 SKU**：“If 条件 → SKU → 为什么”；同时写 “不要选它，如果…”。禁止只说“好评 / 热卖”。
5. **专业来源**：至少一条 university extension / ISA / ANSI / OSHA / USFS 等可回查 URL + 原文 quote；引用的是原文，不是搜索摘要。
6. **没有可选商品时，要写 no-fit**：如果目录里没有满足条件的规格，不强推。
7. **内容单元链接**：指南 ↔ 对比表 ↔ 选型计算器 ↔ 安全清单。

## 3. 首个 pilot：Choosing a log splitter

选它是因为 SO 的 splitter claim 和 10 个 SKU 的参数都在，能真正做一张条件表 + 尺寸表。

现有 catalog 事实：
- splitter Stage 10 个 SKU 全部是 12-ton manual hydraulic；gas / electric / PTO = 0。
- 8 / 10 有明确最大原木尺寸：长度 17.7–18.7 in，直径 7.9–8.0 in。
- 所以 s24（electric vs gas）和 s26（24-inch oak，22–30 ton）目前缺产品与研究证据。SO claim 本身写的是：干直纹 24-in oak → 27–35 ton gas；18-in 直径硬木 → 20+ ton 或先劈半。按 G3，这两题不能强行写“选哪台 GARVEE”。

Pilot 的交付：
1. 新增 comparison 资产：10 个 12-ton 型号的「最大长×直径 / 回程 / 托木架 / 价格」对比表。
2. 改写 Choosing a log splitter：把 “18-in 是长度还是直径” 做成条件表；把 >8 in 直接写成 no-fit，并链接补 SKU 的缺口。
3. 至少 3 条专业来源（读全文后摘 quote 再引用）。候选：UNL Extension G1554、MU Extension G5451、Penn State Extension “Heating with Wood: An Introduction”、UW–Madison Forestry GWQ060。现在只到“候选”，还没进正文。
4. 每条判断句带 rule_id / evidence_id，再做 SO claim binding 和 evidence 审计。

## 4. 当前语义输入的缺口（必须先补）

- 3_语义_claim：332 条、22 个问题；只有 10 个和页面问题题面完全一致。
- 场景语义明细：6,586 条、157 个问题；30/38 题面完全命中。
- 完全没有语义的 8 题：How do I stack firewood to season it fastest? / Splitter stalls on knotty crotch wood—what should I check? / Storm cleanup: how should I sort limbs, logs and firewood? / What bar length do I need to buck 20-inch logs on the ground without pinching? / When should I stop cutting a storm-damaged tree and call a professional? / Which logs should I mill, and which should be firewood? / Big rounds: log lift or vertical splitter? / Do I need a grapple, or will clamp-on forks handle a yearly cleanup?

对没有来源的题目：先采集专业文档 → 抽 quote/claim → 再过 G2/G3；不能先写正文再由模型补事实。

## 5. 没改之前不要再做的

- 继续堆 FAQ、装饰性文案、图片或“Shop this tool” CTA。
- 没有 quote 的数字、规格、优劣对比、“best”“best value”。
- 把 38 个问题平铺成 2 段的答案；先变成 DecisionRule，再决定要不要一篇。

当前 SO audit (qa/so-audit.md) 仍是 needs_review；这份合同是下一轮重写的起点，不是说它已经通过。
