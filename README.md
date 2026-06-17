# zstd-skill: 综述泰斗——55位专家评审坐镇，再也不用纠结图灵还是冯诺伊曼

写一篇好的计算机科学综述到底有多难？你得读完几十上百篇论文，理清技术演进的脉络，设计一个让人信服的分类体系……然后还得祈祷不要漏掉什么重要工作。

**zstd（综述泰斗）** 就是为这个而生的。它不是简单的"帮我写篇论文"——它是一个完整的学术写作工作流，从文献检索到论文终稿，中间还有 55 位"模拟审稿人"帮你挑毛病。整个流程下来，你得到的不仅是一篇论文，还有一份详尽的评审报告。

> 用一句话说：你跟 zstd 说个方向，它帮你把综述从 0 写到 1，中间还有一群"大佬"帮你 review。

---

## 快速上手指南

跟 zstd 聊天，只需要在 kscc 里输入：

```
/zstd 你想综述的方向
```

比如：

```
/zstd 大语言模型的高效推理技术
```

然后你就可以去喝杯咖啡了。系统会自动推进整个流程，中间只需要你在**大纲阶段**确认一下方向（毕竟你是老板）。

启动时系统会问你两个问题：论文语言和 SearXNG 地址。SearXNG 不必自己部署，公共实例也能用（比如 `https://searxng.website`），回车跳过则默认本地 `localhost:8085`。

完成后所有文件会归档到以论文标题命名的独立文件夹里，不再堆在 `output/` 里。

---

## 工作流程：我们是认真的

### ✍️ 第一阶段：文献调研

系统会启动一个"文献检索特工"，通过本地或远程 SearXNG 跑 5-8 轮搜索，把搜到的每篇**论文全文抓下来**读一遍——不只是看摘要，是真的把页面拉下来仔细看。一篇综述的质量，首先取决于你站在多少前人的肩膀上，这一步我们绝不糊弄。

搜索的年份范围会根据当天日期自动推算，不会出现2027年还在搜"2024-2025"的尴尬。

输出：`[title]/research_notes.md`

### 📋 第二阶段：大纲设计

基于调研结果，系统会生成一个到子节级别的详细大纲（包括每节写多长、放什么表格、引用哪些论文）。然后它会**打住**，等你点头。

> 你说了算 — 觉得哪里结构不对？直接改。

大纲保存到：`[title]/outline.md`

### 📝 第二点五阶段：标题、摘要与关键词

章节动笔之前，先把论文的门面定下来。系统会写好三段式摘要（背景与问题 → 分类与发现 → 意义与挑战）、标题和关键词，给你过目确认后再进入写作。

保存到：`[title]/abstract.md`

### ✏️ 第三阶段：分章节写作

每个章节由独立的子 agent 负责撰写。它们会各自去补充搜索最近 3 年的文献，确保你拿到的是**最新鲜**的综述。各个章节风格统一、引用互不冲突、术语一致——这不是简单的堆砌，是真的在协作。

初稿保存到：`[title]/draft_paper.md`

### 👨‍🏫 第四阶段：模拟专家评审（三轮）

这是 zstd 最特别的地方。评审团**固定 8-10 位专家**，其中**至少 2 位出版/写作专家**专门审版面、格式和语言——无论你的论文是什么主题，这一项都不能省。

#### 第 1 轮：每个专家独立审稿

从 55 位专家库中选取 8-10 位，覆盖论文涉及的所有领域，外加 2 位写作专家。每位专家从自己的专业视角给出结构化评审：

| 评分维度 | 权重 | 什么意思 |
|---|---|---|
| Technical Depth | 25% | 技术讲得够不够深、够不够准 |
| Coverage & Taxonomy | 20% | 文献覆盖全不全、分类合不合理 |
| Clarity & Writing | 15% | 文字好不好读、术语到不到位 |
| Novelty & Insight | 15% | 有没有自己的洞见和思考 |
| Experimental Rigor | 15% | 实验对比扎不扎实 |
| Citation Completeness | 10% | 引用有没有遗漏 |

每人还会给出 verdict（接收 / 小修 / 大修 / 拒稿）和具体的改进建议。

> 比如 Geoffrey Hinton 会说："直觉比公式更重要，你们不能把神经网络当黑盒"；而 Linus Torvalds 会说："每秒几千万次请求的系统里跑神经网络？你认真的？"

评审保存到：`[title]/reviews/`

#### 第 2 轮：专家互评

每位专家阅读另外两位的评审，回应："我同意他的观点吗？他提出的问题我漏了吗？"——这模拟的是真实学术会议的交叉评审环节。

交叉评审保存到：`[title]/reviews/*_cross.md`

#### 第 3 轮：共识合成

系统汇总所有评审，找出**共识最强的优点**和**共识最强的问题**——这些就是你最需要修的 bug。同时标出专家们有争议的地方（说明这里确实值得商榷）。

共识报告：`[title]/review_consensus.md`

### 🔧 第五阶段：修订与终稿

系统会按共识报告的优先级，执行三轮修订：
1. **Critical**：修共识指出的硬伤
2. **Enhancement**：采纳有价值的个性化建议
3. **Polish**：优化语言和格式

终稿：`[title]/survey_paper.md`

### ⚖️ 第五点五阶段：终审

修订完成后，原班专家再审修订稿，给出最终裁定。每位专家只写简短评价 + 终审结论，不重复完整评审。

终审文件保存到：`[title]/reviews/*_final.md`

### 📊 第六阶段：质量报告与归档

系统生成 HTML 评审报告（含动态终审结论和 verdict 分布），然后给出一张质量总结卡片：字数、引用数、图表数、专家均分、verdict 分布等。最后把整个 `output/` 文件夹重命名为论文标题，归档完成。

---

## 那些"审稿人"们

zstd 内置了 **55 位模拟专家**，分成 13 个组（按领域和视角划分）：

| 组别 | 他们在乎什么 | 代表 |
|---|---|---|
| 🏆 图灵奖级导师 | 顶层架构、学术品味、核心直觉 | Hinton, LeCun, Patterson, Knuth |
| 🤖 AI / 机器学习 | 主流技术梳理、分类体系 | Andrew Ng, 周志华, Michael Jordan |
| 👁️ NLP / 视觉 | 应用深度、关键技术解析 | 李飞飞, 何恺明, Karpathy |
| 🖥️ 数据 / 网络 / 系统 | 基础设施、分布式、工程落地 | Jeff Dean, Linus Torvalds, Stonebraker |
| 🔐 安全 / 理论 / 交叉 | 边界探索、形式化、社会影响 | Dawn Song, Micali, Tim Berners-Lee |
| 📝 学术写作 | 版面格式、语言规范、审稿视角 | Justin Zobel, Simon Peyton Jones |
| 🏭 行业领袖 | 商业价值、算力趋势、第一性原理 | Sam Altman, Jensen Huang, Elon Musk |
| 🔧 软件工程 | 抽象层次、模块化、架构决策 | Barbara Liskov, Fred Brooks, Martin Fowler |
| 🔤 编程语言 | 类型系统、语言设计、工程实现 | Bjarne Stroustrup, Guido van Rossum, Rob Pike |
| 👤 人机交互 | 可用性、认知负荷、用户心理 | Don Norman, Jakob Nielsen |
| 🎨 图形 / 可视化 | 并行计算、渲染、几何直觉 | Pat Hanrahan, Jim Blinn |
| 🤖 机器人 / 具身智能 | 物理-感知耦合、真实世界鲁棒性 | Rodney Brooks, Marc Raibert |
| 🧬 生物信息 | 计算方法在生物学中的应用 | David Haussler |

每位专家在 `experts_prompts.md` 里都有完整的人格设定——不是简单的 "score + comment"，而是有性格、有立场、有时候还会互相抬杠的。

> 注：HTML 评审报告只显示实际写了 review 的专家，不会用默认模板充数。

---

## 技能文件结构

```
.claude/skills/zstd/
├── SKILL.md                    # 主技能（6+ 阶段工作流）
├── search_protocol.md          # 文献检索协议
├── write_protocol.md           # 章节写作协议
├── experts.md                  # 55 位专家名册与分组
├── experts_prompts.md          # 55 位专家人格设定（43 KB）
└── scripts/
    ├── search.py               # SearXNG 搜索客户端（支持自定义 URL）
    └── compile_reviews.py      # HTML 评审报告生成器（含终审结论）
```

---

## 输出结构

所有文件最终归档到以论文标题命名的文件夹：

```
[Sanitized_Paper_Title]/
├── abstract.md
├── research_notes.md
├── outline.md
├── sections/
│   ├── chapter_1_3.md
│   ├── chapter_4.md
│   └── ...
├── draft_paper.md
├── reviews/
│   ├── Geoffrey_Hinton.md
│   ├── Geoffrey_Hinton_cross.md
│   ├── Geoffrey_Hinton_final.md
│   └── ...
├── review_consensus.md
├── survey_paper.md
└── expert_reviews.html
```

---

## 你需要准备什么

| 需要 | 说明 |
|---|---|
| **kscc (Claude Code)** | 运行这个技能的环境 |
| **SearXNG 实例** | 本地 `localhost:8085` 或远程 URL（启动时会询问） |
| **Python 3** | 跑两个脚本用 |
| **网络** | WebFetch 需要访问 arxiv.org、dl.acm.org 等 |

### 关于 SearXNG

启动时系统会问你 SearXNG 地址。你有三种选择：
- 本地部署（默认 `http://localhost:8085`）
- 公共实例（如 `https://searxng.website`）
- 回车跳过，使用默认值

---

## 最后

zstd 是开箱即用的，但它的好坏最终取决于你的反馈。大纲阶段你会被问到"这个结构行不行？"——那是它最需要你的时刻。其他的，交给它就好。

如果有问题或者想法，这里就是项目目录，随便改。