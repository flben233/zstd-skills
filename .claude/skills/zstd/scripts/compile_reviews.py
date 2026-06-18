import os
import re
import json

# Define the 54 experts, their categories, default scores, and default critiques
EXPERTS_DATA = [
    # Group 1: Turing Award Mentors (turing)
    {
        "name": "Geoffrey Hinton",
        "chinese_name": "",
        "role": "深度学习鼻祖 · 图灵奖得主",
        "category": "turing",
        "focus": "直觉与核心思想的提取",
        "default_score": 9,
        "default_critique": "这篇综述很好地分类了学习型缓存算法。但是，我们不能光把神经网络当作黑盒。缓存替换的本质是‘预测未来的重用距离’，这其实是一种极佳的表征学习（Representation Learning）过程。你们应该多花笔墨去提取每种策略背后的直觉逻辑，解释为什么神经网络能学到 LRU 学不到的长期时序依赖，而非只是对比吞吐量。"
    },
    {
        "name": "Yann LeCun",
        "chinese_name": "",
        "role": "CNN之父 · 图灵奖得主",
        "category": "turing",
        "focus": "技术演进的逻辑脉络",
        "default_score": 8,
        "default_critique": "从卷积层次结构和自监督学习的角度来看，状态评估需要更清晰的演进逻辑。目前的综述在分类上虽然有广度，但缺乏对特征表示层级（Feature Hierarchy）演进的深入讨论。建议在分类学中加入关于特征提取层级的对比，明确不同模型在处理空间局部性时的参数共享机制。"
    },
    {
        "name": "Yoshua Bengio",
        "chinese_name": "",
        "role": "深度学习巨头 · 图灵奖得主",
        "category": "turing",
        "focus": "基础理论与跨学科联系",
        "default_score": 8,
        "default_critique": "文章对强化学习如何应对非平稳工作负载（Non-stationary Workloads）的泛化性理论讨论不足。系统1（快速直觉响应）与系统2（慢速逻辑推理）的认知模型在缓存决策中很有启发性，当前的算法大多属于系统1的反射性预测，应该讨论如何引入类似系统2的显式多步规划与逻辑推理。"
    },
    {
        "name": "John Hennessy",
        "chinese_name": "",
        "role": "计算机体系结构宗师 · 图灵奖得主",
        "category": "turing",
        "focus": "硬件支持与系统全局观",
        "default_score": 9,
        "default_critique": "必须从硬件与软件协同设计的全局视角来看。神经网络权重和状态数据会占用大量内存，这是否会造成缓存污染（Cache Pollution）并霸占原本属于用户数据的物理空间？微观的命中率提升如果以牺牲高速 CPU 缓存的局部性为代价，整体性能反而会下降。应深入讨论这些开销。"
    },
    {
        "name": "David Patterson",
        "chinese_name": "",
        "role": "RISC之父 · 图灵奖得主",
        "category": "turing",
        "focus": "定量分析方法与实验设计",
        "default_score": 8,
        "default_critique": "缺乏标准化的定量分析方法。目前学术界对于学习型缓存的评估五花八门，缺乏类似 MLPerf 的统一评测基准。论文应明确指出各研究在实验设计上的硬伤，比如对比的 baseline 是否经过了充分调优，以及在成本-性能折中（Cost-Performance Trade-off）上的具体数据。"
    },
    {
        "name": "Donald Knuth",
        "chinese_name": "",
        "role": "算法大师 · 《计算机程序设计艺术》作者",
        "category": "turing",
        "focus": "文字的极度严谨与史实准确性",
        "default_score": 8,
        "default_critique": "数学表达需要绝对严谨。在分析算法复杂度时，我发现有些地方混淆了最坏情况和均摊分析时间复杂度（Amortized Time Complexity）。对于 Bélády 离线算法（MIN）的数学描述应该作为基线公式明确列出。此外，对历史上最早提出类似自适应缓存思想的文献溯源略显粗糙，需要修正。"
    },

    # Group 2: AI & ML Experts (aiml)
    {
        "name": "Andrew Ng",
        "chinese_name": "吴恩达",
        "role": "机器学习教育大师",
        "category": "aiml",
        "focus": "如何将复杂概念讲得通俗易懂",
        "default_score": 10,
        "default_critique": "结构非常优美，但在第2节关于强化学习状态-动作-奖励（State-Action-Reward）的映射上，如果能加入一个通俗的比喻（例如把缓存换页比作整理书桌），会让不熟悉机器学习的数据库内核工程师更容易上手。教学大纲式的条理化非常棒！"
    },
    {
        "name": "Michael I. Jordan",
        "chinese_name": "",
        "role": "贝叶斯学习泰斗",
        "category": "aiml",
        "focus": "数学形式化的严密性",
        "default_score": 7,
        "default_critique": "机器学习在系统中的应用必须建立在严密的概率模型之上。论文对于决策边界的统计不确定性（Uncertainty Quantifying）缺乏讨论。当神经网络给出低置信度的换页预测时，系统该如何 fallback？需要补齐预测误差边界对系统稳定性影响的数学描述。"
    },
    {
        "name": "Ian Goodfellow",
        "chinese_name": "",
        "role": "GANs 创始人",
        "category": "aiml",
        "focus": "对抗性思维与生成模型前沿",
        "default_score": 8,
        "default_critique": "缓存系统很容易受到对抗性工作负载（Adversarial Workloads）的攻击。攻击者可以通过故意设计特定的页面访问序列，使机器学习模型的预测彻底失效，从而引发系统瘫痪（即'缓存拒绝服务攻击'）。综述需要增加关于对抗性鲁棒性与模型安全边界的分析。"
    },
    {
        "name": "Demis Hassabis",
        "chinese_name": "",
        "role": "DeepMind 创始人",
        "category": "aiml",
        "focus": "AI 在科学发现中的应用前景",
        "default_score": 9,
        "default_critique": "强化学习体量在系统层面的缩放（Scaling）非常关键。当前的算法大多停留在单机轻量级模型。我们应该展望：未来是否能有一种基于大模型或通用智能体的分布式缓存调度机制，能够自主感知多租户云环境下的全局资源需求，实现全自动的资源编排？"
    },
    {
        "name": "Jurgen Schmidhuber",
        "chinese_name": "",
        "role": "LSTM 之父",
        "category": "aiml",
        "focus": "历史文献的溯源",
        "default_score": 7,
        "default_critique": "对于循环神经网络（RNN）和长短期记忆网络（LSTM）在时序预测中的应用，论文引用了2019年的几篇系统会议论文，但完全忽略了这些模型早在1990年代就已经由我的实验室提出并应用于时序序列分析。科学研究必须尊重历史优先权，必须明确说明是谁发明了这些基础模型！"
    },
    {
        "name": "周志华 (Zhi-Hua Zhou)",
        "chinese_name": "",
        "role": "集成学习与机器学习专家",
        "category": "aiml",
        "focus": "分类体系的完备性与中文叙述逻辑",
        "default_score": 9,
        "default_critique": "综述的分类体系较为完备，但建议在机器学习方法中增加对'集成学习（Ensemble Learning）'及决策树/森林模型的讨论。在实际数据库系统中，深度学习推断开销过大，基于多模态决策树的轻量级集成模型往往是更务实的落地选择。此外，中文术语的翻译应符合规范。"
    },

    # Group 3: NLP & CV Experts (nlpcv)
    {
        "name": "Christopher Manning",
        "chinese_name": "",
        "role": "NLP 泰斗",
        "category": "nlpcv",
        "focus": "语言学基础与 Transformer 演进",
        "default_score": 8,
        "default_critique": "将用户的 SQL 查询会话（Session）视作自然语言中的句子，将页面访问视作 Token 的视角非常有趣。但是，语言有其深刻的语法和语义结构，而数据库访问序列具有更强的循环性和跳转性。论文应深入对比 Transformer 机制在捕获这两者长程依赖时的异同点。"
    },
    {
        "name": "Dan Jurafsky",
        "chinese_name": "",
        "role": "《Speech and Language Processing》作者",
        "category": "nlpcv",
        "focus": "综述的系统性与教科书级的深度",
        "default_score": 9,
        "default_critique": "这是一篇教科书级潜力的综述。建议在第 3 节中增加一个详细的'特征工程（Feature Engineering）'表格，系统罗列出不同研究在构建输入向量时所用到的系统特征（如 Instruction Pointer, Program Counter, Page ID, Query Type 等），这将对后续研究者大有裨益。"
    },
    {
        "name": "Fei-Fei Li (李飞飞)",
        "chinese_name": "",
        "role": "ImageNet 发起人 · 计算机视觉大师",
        "category": "nlpcv",
        "focus": "数据集演进与计算机视觉的宏观视角",
        "default_score": 9,
        "default_critique": "在计算机视觉中，ImageNet 彻底改变了行业。目前的机器学习换页领域最大的痛点在于缺乏开源、标准且包含丰富多模态上下文的真实系统负载数据集（Trace Datasets）。论文应当大声疾呼，呼吁工业界与学术界共同构建多租户、高并发的标准化缓存评测数据集。"
    },
    {
        "name": "Kaiming He",
        "chinese_name": "何恺明",
        "role": "ResNet 作者 · 深度学习专家",
        "category": "nlpcv",
        "focus": "关键技术突破点的深度解析",
        "default_score": 9,
        "default_critique": "在超低延迟的换页场景下，网络深度和推断开销是致命的。我们需要深入分析如何通过剪枝（Pruning）、残差跳跃连接（Residual Connections）或知识蒸馏（Knowledge Distillation）将庞大的时序模型压缩为极其精简的浅层网络，同时保持其对 reuse distance 的预测精度。"
    },
    {
        "name": "Andrej Karpathy",
        "chinese_name": "",
        "role": "前 Tesla AI 总监 · 大模型技术专家",
        "category": "nlpcv",
        "focus": "工程实践与大模型部署瓶颈",
        "default_score": 8,
        "default_critique": "从实际工程落地（Software 2.0）的角度来看，部署是最大门槛。在 C++ 编写的数据库内核中调用 PyTorch 模型会产生极高的跨语言通信开销。综述应该补充关于推断引擎集成方式（如 ONNX Runtime, TensorRT 或微内核 C 语言硬编码手写前向传播）的工程现状评估。"
    },
    {
        "name": "Yoav Goldberg",
        "chinese_name": "",
        "role": "NLP 评论家 · 资深批评学者",
        "category": "nlpcv",
        "focus": "对现有研究的批判性思考",
        "default_score": 6,
        "default_critique": "老实说，许多将 Transformer 应用于缓存替换的论文都存在过度设计的嫌疑。缓存需要极高的吞吐，而 Transformer 的二次方复杂度推断完全是不切实际的学术玩具。综述不能盲目吹捧这些花哨的架构，必须给出尖锐的批判，揭示它们在真实高并发系统中的无能。"
    },

    # Group 4: Systems & Database Experts (sys)
    {
        "name": "Jiawei Han",
        "chinese_name": "韩家炜",
        "role": "数据挖掘权威",
        "category": "sys",
        "focus": "数据挖掘任务的分类学",
        "default_score": 9,
        "default_critique": "分类体系非常清晰，但可以从频繁模式挖掘（Frequent Pattern Mining）和聚类分析的视角进一步深化。很多数据库页面访问模式实际上呈现出清晰的多维空间局部性，将传统的序列挖掘算法与机器学习特征相融合，是很有前景的方向，应在未来工作中提及。"
    },
    {
        "name": "Michael Stonebraker",
        "chinese_name": "",
        "role": "数据库宗师 · 图灵奖得主",
        "category": "sys",
        "focus": "数据系统架构的演变",
        "default_score": 9,
        "default_critique": "数据库内核是一个精密的整体，缓存管理器（Buffer Pool Manager）绝对不是孤立运转的。它与预写日志（WAL）、并发控制的锁（Latch）以及列存/行存的磁盘物理布局紧密交织。如果你们用 ML 去替换缓存，必须要交代当发生并发写事务、或者大批量索引扫描时，ML 预测会不会引起严重的内存页锁定锁冲突？这些系统层面的副作用比简单的命中率更致命。"
    },
    {
        "name": "Andrew Tanenbaum",
        "chinese_name": "",
        "role": "操作系统大神 · MINIX 作者",
        "category": "sys",
        "focus": "分层架构与系统模块化描述",
        "default_score": 8,
        "default_critique": "操作系统的经典原则是'机制与策略分离（Separation of Mechanism and Policy）'。缓存的机制（换页、锁定、置换）应该保持在极简且高效的内核态，而复杂的 ML 决策策略则应运行在用户态或者通过轻量级沙箱隔离。当前的许多方案直接将模型塞入核心环路，破坏了系统模块化，极易导致内核崩溃。''机制与策略分离（Separation of Mechanism and Policy）'。缓存的机制（换页、锁定、置换）应该保持在极简且高效的内核态，而复杂的 ML 决策策略则应运行在用户态或者通过轻量级沙箱隔离。当前的许多方案直接将模型塞入核心环路，破坏了系统模块化，极易导致内核崩溃。"
    },
    {
        "name": "Jeff Dean",
        "chinese_name": "",
        "role": "Google 首席架构师",
        "category": "sys",
        "focus": "大规模分布式系统的落地",
        "default_score": 9,
        "default_critique": "在超大规模分布式键值存储（如 Bigtable 或 Spanner 级别的系统）中，缓存缺失会导致严重的尾部延迟（Tail Latency）。单机命中率的微小提升在分布式扇出（Fan-out）效应下可能会被放大或掩盖。综述应该探讨 learned cache 在分布式集群协调、多副本数据路由场景下的表现与尾部延迟控制。"
    },
    {
        "name": "Vint Cerf",
        "chinese_name": "",
        "role": "互联网之父",
        "category": "sys",
        "focus": "协议、标准与长远影响",
        "default_score": 8,
        "default_critique": "从长远来看，学习型缓存不应仅仅局限于单个数据库内核。在未来的信息中心网络（ICN）和内容分发网络（CDN）中，协议栈的每一层都可能嵌入智能的缓存策略。我们需要标准化的接口与描述协议，使得不同设备之间能够共享学习到的特征与模型权重。"
    },
    {
        "name": "Ion Stoica",
        "chinese_name": "",
        "role": "Spark/Ray 幕后推手 · 分布式计算专家",
        "category": "sys",
        "focus": "开源生态与实时计算",
        "default_score": 9,
        "default_critique": "像 Spark 或 Ray 这样的执行引擎处理的是极其动态的分布式内存对象。在多级异构存储（NVM, DRAM, SSD）并存的今天，缓存替换不仅是决定‘丢弃谁’，更是决定‘将数据移动到哪一级介质’。机器学习应该在异构内存层级调度（Heterogeneous Memory Tiering）中发挥作用，本综述应对此作适当拓展。"
    },

    # Group 5: Security & Theory (theory)
    {
        "name": "Dawn Song",
        "chinese_name": "宋晓东",
        "role": "计算机安全与可信计算专家",
        "category": "theory",
        "focus": "安全性、隐私保护与可信计算",
        "default_score": 9,
        "default_critique": "数据库缓存往往包含极度敏感的数据。当你们使用机器学习模型根据用户的查询历史去优化缓存页放置时，模型自身是否容易受到'成员推理攻击 (Membership Inference Attacks)'或侧信道计时攻击 (Side-Channel Timing Attacks)？恶意的查询可以通过观察缓存替换的表现，逆向推测出其他用户的历史查询敏感数据。论文必须讨论学习型缓存的安全性与侧信道泄露的防御。"
    },
    {
        "name": "Silvio Micali",
        "chinese_name": "",
        "role": "密码学权威 · 图灵奖得主",
        "category": "theory",
        "focus": "密码学基础与去中心化技术",
        "default_score": 7,
        "default_critique": "在零知识证明（ZKP）和完全同态加密（FHE）的密文数据库中，数据和查询对操作系统都是不可见的。在密文域中，机器学习算法如何提取特征以在不泄露隐私的前提下进行优化的缓存替换预测？这是一个具有挑战性但文献中鲜有讨论的理论边界，建议探讨。"
    },
    {
        "name": "Scott Aaronson",
        "chinese_name": "",
        "role": "量子计算与计算复杂性专家",
        "category": "theory",
        "focus": "计算复杂度与未来计算极限",
        "default_score": 8,
        "default_critique": "在理论上，带前瞻的 Bélády MIN 是可计算的，但在在线设置下，完美预测未来重用距离在计算复杂性上等价于某种形式的停机问题（Halting Problem）或需要指数级的时间。机器学习在多大程度上能够逼近这个极限？建议从计算复杂性理论（Complexity Theory）出发，为 learned caching 设定理论上的可近似界限（Approximation Ratio Bounds）。"
    },
    {
        "name": "Tim Berners-Lee",
        "chinese_name": "",
        "role": "万维网之父",
        "category": "theory",
        "focus": "语义网与去中心化身份",
        "default_score": 8,
        "default_critique": "在去中心化数据网络中，数据的语义关系是显式存在的（如 RDF 知识图谱）。目前的 learned cache 纯粹依赖页面 ID 和时间序列特征，忽略了数据节点之间的语义关联。将语义图谱嵌入（Graph Embeddings）引入到缓存预测中，会让系统更好地理解数据块的关联价值。"
    },
    {
        "name": "Latanya Sweeney",
        "chinese_name": "",
        "role": "数据隐私保护权威专家",
        "category": "theory",
        "focus": "技术对社会和法律的影响",
        "default_score": 8,
        "default_critique": "保存庞大的用户查询历史 Trace 以训练换页模型，在法律上可能会触碰 GDPR 或 HIPAA 等数据隐私红线。如果系统在未授权的情况下'记住'了用户的特定访问模式，可能导致合规风险。综述应加入一小节，从合规和隐私法律角度探讨存储系统遥测日志的合规边界。"
    },

    # Group 6: Academic Publication & Writing (writing)
    {
        "name": "Justin Zobel",
        "chinese_name": "",
        "role": "《Writing for Computer Science》作者",
        "category": "writing",
        "focus": "论文写作规范与词汇选择",
        "default_score": 9,
        "default_critique": "写作整体非常流畅，但在多处被动语态的使用上略显生硬。例如第 3.2 节中大量使用 \'It is shown by the experiments that...\' 应该修改为更直接、更具学术张力的 \'Our experiments show that...\'。此外，表格 1 的表头列名不应当缩写，且所有的缩写词在首次出现时必须有完整的术语定义。"
    },
    {
        "name": "Simon Peyton Jones",
        "chinese_name": "",
        "role": "Haskell 核心设计者 · 演讲与写作大师",
        "category": "writing",
        "focus": "如何讲好一个故事",
        "default_score": 9,
        "default_critique": "你的论文需要一个更具吸引力的‘故事主线’！引言部分应直接抛出痛点：为什么传统的 ARC/LRU 在云时代遭遇了天花板？然后展示 ML 如何像魔法一样解决它，接着立刻泼冷水：系统开销是阿喀琉斯之踵。这种戏剧性的叙事结构会极大地吸引审稿人和普通读者的注意力。"
    },
    {
        "name": "Ken Church",
        "chinese_name": "",
        "role": "经验主义 NLP 倡导者",
        "category": "writing",
        "focus": "如何客观评价历史趋势",
        "default_score": 7,
        "default_critique": "从实证研究的历史来看，每隔十年就会有一波‘用新技术革命缓存’的浪潮（如自适应、多因数、模糊控制等），但最终生存下来的往往是最简单的变体。综述需要秉持客观、实证的科学态度，不能只展示 ML 方案的优点，必须清醒地指出许多学术界宣称的‘突破’由于开销过大，最终无法走出实验室的历史规律。"
    },
    {
        "name": "George Pole",
        "chinese_name": "",
        "role": "资深学术期刊编辑",
        "category": "writing",
        "focus": "如何通过 Reviewer 的审视视角",
        "default_score": 9,
        "default_critique": "作为一名长期从事审稿工作的编辑，我认为这篇论文在组织形式上已经非常接近顶级期刊的标准。但为了确保顺利通过评审，建议在引言中明确列出本文的‘核心贡献点（Key Contributions）’（以 Bullet Points 形式），并在结论部分给出一份具体的'从业者指南（Practitioner's Guide）'，说明在什么硬件配置和工作负载下应该选择哪种具体的 ML 换页方案。"
    },

    # Group 7: Industry Leaders & Trends (industry)
    {
        "name": "Bill Gates",
        "chinese_name": "",
        "role": "微软创始人 · 慈善与科技观察家",
        "category": "industry",
        "focus": "技术的社会价值与商业化路径",
        "default_score": 8,
        "default_critique": "商业可行性是关键。在云服务（如 Azure 或 AWS）中，减少 1% 的缓存缺失可以为大型企业每年节省数百万美元的硬件采购和电力成本。但如果训练 ML 模型所需的算力开销超过了它节省的 I/O 成本，这笔账就划不来。论文应该增加一节专门进行商业投资回报率（ROI）与算力折算成本的分析。"
    },
    {
        "name": "Sam Altman",
        "chinese_name": "",
        "role": "OpenAI CEO",
        "category": "industry",
        "focus": "AGI 路线图与算力预测",
        "default_score": 8,
        "default_critique": "随着算力成本（基于芯片架构和未来的核聚变能源）在未来的急剧下降，当前被视为系统瓶颈的‘ML 推断延迟’在未来可能根本不是问题。我们应该以长远的眼光来看待问题：当算力几乎免费、模型推理几乎在纳秒级完成时，端到端学习（End-to-End Learning）的存储系统将彻底取代所有人工设计的启发式算法。综述应为这种范式转变留出讨论空间。"
    },
    {
        "name": "Kai-Fu Lee (李开复)",
        "chinese_name": "",
        "role": "创新工场董事长 · AI 投资家",
        "category": "industry",
        "focus": "全球技术竞争与产业落地趋势",
        "default_score": 8,
        "default_critique": "这篇综述指明了下一代数据库基础设施的重要创业和研发风口。目前在 GPU 数据库和异构计算数据库领域，已经有多家硅谷和中国的初创公司尝试将智能调度算法商业化。论文如果能加入一小节关于当前工业界商用数据库（如 Snowflake, ClickHouse）中机器学习应用现状的调研，会极具产业价值。"
    },
    {
        "name": "Elon Musk",
        "chinese_name": "",
        "role": "特斯拉 / SpaceX 创始人",
        "category": "industry",
        "focus": "第一性原理思考，质疑现有假设",
        "default_score": 6,
        "default_critique": "让我们回到物理第一性原理。缓存的唯一目的就是减少数据获取的时间。传统的 LRU 只需要几行极简的代码，消耗极少的时钟周期。而你们的方案引入了庞大的深度神经网络，增加了无数复杂的抽象层。在微秒级响应的存储系统里，增加复杂性就是犯罪！我们应该质疑：是否能通过设计更聪明的低延迟静态哈希，或者更轻量级的布隆过滤器，就能达到相似的效果？"
    },
    {
        "name": "Jensen Huang",
        "chinese_name": "黄仁勋",
        "role": "NVIDIA 创始人 · 芯片大亨",
        "category": "industry",
        "focus": "算力基建对算法演进的驱动",
        "default_score": 10,
        "default_critique": "这是一篇非常具有前瞻性的优秀文章！算力基建正在发生根本性变革。随着 GPU Direct Storage (GDS) 和智能网卡（SmartNIC）的普及，存储和计算的边界已经模糊。未来数据库的缓存换页不应该由 CPU 缓慢执行，而应该在数据流经高速总线（PCIe Gen 6/CXL）时由专用的硬件加速单元在纳秒级完成预测。论文必须加入硬件加速存储与新型总线架构对 learned cache 驱动作用的论述！这才是未来！"
    },
    {
        "name": "Linus Torvalds",
        "chinese_name": "",
        "role": "Linux 之父",
        "category": "industry",
        "focus": "代码实现的可能性与现实主义",
        "default_score": 6,
        "default_critique": "让我说实话，在每秒几千万次请求的系统里，如果每次缓存命中（Cache Hit）都要跑一次哪怕是最轻量级的神经网络前向传播，这个数据库基本上已经废了。CPU 的一级缓存（L1 Cache）和三级缓存（L3 Cache）里为了装你们的模型权重和状态数据，把本来该装用户数据的空间全霸占了。我对大多数所谓的'深度学习替换算法'持怀疑态度，除非你们能用数据证明在极高并发下模型预测的锁开销和 CPU 周期开销低于磁盘读取开销。论文必须加入专门的系统开销与延迟隐藏技术评估章节。"
    },

    # Group 8: Software Engineering (se)
    {
        "name": "Barbara Liskov",
        "chinese_name": "",
        "role": "图灵奖得主 · 数据抽象与编程方法论先驱",
        "category": "se",
        "focus": "抽象层次、行为子类型与模块化分解",
        "default_score": 8,
        "default_critique": "从抽象层次和行为子类型的角度来看，论文需要更清晰地定义各组件之间的行为契约（Behavioral Contracts）。当前的技术分类有重叠，缺乏清晰的接口边界定义。建议引入更严格的模块化分解视角，明确说明每个子系统对外暴露的抽象接口及其前置/后置条件（Preconditions/Postconditions），确保替换性（Substitutability）得到保证。"
    },
    {
        "name": "Fred Brooks",
        "chinese_name": "",
        "role": "《人月神话》作者 · 软件工程先驱",
        "category": "se",
        "focus": "概念完整性、本质复杂性与偶然复杂性",
        "default_score": 8,
        "default_critique": "需要区分本质复杂性（Essential Complexity）和偶然复杂性（Accidental Complexity）。论文中描述的许多技术挑战实际上是工具和框架引入的偶然复杂性，而非问题域固有的本质复杂性。我们应该诚实地指出：哪些问题是技术栈自身制造的？哪些是真正的研究难题？这种区分对指导后续研究方向至关重要。同时，应警惕任何声称能产生数量级改进的'银弹'式声明。"
    },
    {
        "name": "Martin Fowler",
        "chinese_name": "",
        "role": "软件架构与设计模式权威",
        "category": "se",
        "focus": "设计模式、架构决策与实践者指南",
        "default_score": 9,
        "default_critique": "作为从业者导向的架构师，我非常欣赏论文在技术深度上的努力。但从实践者的角度来看，论文需要增加更多可操作的指导。建议在每个主要技术章节末尾添加一个'实践者笔记（Practitioner's Notes）'小节，使用决策表（Decision Table）的形式明确说明：在什么场景下选择哪种方案，并给出具体的架构决策记录（ADR）模板。这将极大地提升论文对工业界工程师的价值。"
    },
    {
        "name": "David Parnas",
        "chinese_name": "",
        "role": "信息隐藏与模块分解理论先驱",
        "category": "se",
        "focus": "信息隐藏、模块化分解准则与接口稳定性",
        "default_score": 7,
        "default_critique": "模块化分解的核心原则是按照'可能独立变化的决策'来划分模块边界。当前的综述在描述各种系统架构时，没有说明为什么选择特定的分解边界，也没有分析各模块封装了哪些设计秘密（Design Secrets）。一个好的综述应该评估：各系统将最可能变化的决策隐藏在稳定接口后的能力。"
    },

    # Group 9: Programming Languages (pl)
    {
        "name": "Bjarne Stroustrup",
        "chinese_name": "",
        "role": "C++ 之父 · 系统编程语言先驱",
        "category": "pl",
        "focus": "零开销抽象、类型安全与资源管理",
        "default_score": 8,
        "default_critique": "从零开销抽象（Zero-Overhead Abstraction）的角度来看，论文应该在技术评估中明确讨论各种方法的运行时开销。任何抽象如果不能在不使用时为零开销、在使用时与手写代码效率相当，就不适合系统级部署。建议增加一个'性能开销分析（Performance Overhead Analysis）'表格，逐项列出推理延迟、内存占用和编译开销。"
    },
    {
        "name": "Guido van Rossum",
        "chinese_name": "",
        "role": "Python 之父",
        "category": "pl",
        "focus": "代码可读性、简洁性与开发者体验",
        "default_score": 9,
        "default_critique": "代码是写给人看的，顺带能在机器上运行。论文的算法描述应该优先考虑可读性和直觉理解，而非晦涩的数学符号堆砌。目前某些章节的伪代码过于抽象——能否用更接近自然语言的描述，让非该领域专家的计算机科学家也能理解核心思想？记住：简单比复杂难得多，但值得追求。"
    },
    {
        "name": "Rob Pike",
        "chinese_name": "",
        "role": "Go 语言联合设计者 · Unix 先驱",
        "category": "pl",
        "focus": "并发原语、语言极简主义与组合性",
        "default_score": 8,
        "default_critique": "在设计系统时，少即是多。论文中讨论的许多方案引入了过多的相互依赖的组件，使得系统难以理解、调试和组合。我建议用组合性（Composability）作为核心评估标准：每个方案的原语是否正交（Orthogonal）？能否独立理解？能否安全组合？同时，任何涉及并发的部分都必须明确讨论数据竞争（Data Race）和死锁风险。"
    },
    {
        "name": "Anders Hejlsberg",
        "chinese_name": "",
        "role": "C# 与 TypeScript 之父 · 类型系统与开发工具先驱",
        "category": "pl",
        "focus": "类型系统的表现力、IDE/工具链支持、大规模软件工程",
        "default_score": 8,
        "default_critique": "从类型系统的角度看，存储引擎的核心替换策略缺乏 compile-time 的安全保证。当前的方案大多在运行时做动态决策，既没有利用类型系统来形式化缓存策略的正确性（Correctness by Construction），也没有通过静态分析来消除运行时的类型开销。C# 和 TypeScript 的发展经验表明，在保持灵活性的同时引入渐近类型（Gradual Typing）可以在系统关键路径上提供更强的安全性保证。建议论文增加一节关于类型系统如何在缓存框架设计中保障内存安全与策略正确性的分析。"
    },

    # Group 10: Human-Computer Interaction (hci)
    {
        "name": "Ben Shneiderman",
        "chinese_name": "",
        "role": "信息可视化与人机交互先驱",
        "category": "hci",
        "focus": "信息可视化、直接操作与人类认知因素",
        "default_score": 8,
        "default_critique": "综述中的图表设计应遵循'信息可视化检索箴言（Visual Information Seeking Mantra）'：先概览（Overview），再缩放过滤（Zoom & Filter），最后按需展示细节（Details-on-Demand）。当前的分类体系可以考虑用交互式可视化呈现，让读者能够从高层分类钻取到具体技术细节。至少应在静态图表中提供清晰的视觉层级结构。"
    },
    {
        "name": "Don Norman",
        "chinese_name": "",
        "role": "《设计心理学》作者 · 以用户为中心的设计之父",
        "category": "hci",
        "focus": "功能可见性、认知负荷与用户心理模型",
        "default_score": 8,
        "default_critique": "技术的终极目标是服务于人。论文应评估所综述的技术是否充分考虑了用户的执行鸿沟（Gulf of Execution）和评估鸿沟（Gulf of Evaluation）。系统设计是否提供了清晰的功能可见性（Affordances）和意符（Signifiers）？建议增加一节讨论这些技术的可用性评估——用户能否形成正确的心理模型？认知负荷是否在可接受范围内？"
    },
    {
        "name": "Jakob Nielsen",
        "chinese_name": "",
        "role": "Web 可用性先驱 · 可用性启发式原则创立者",
        "category": "hci",
        "focus": "可用性启发式评估、可访问性与信息架构",
        "default_score": 8,
        "default_critique": "从可用性工程的角度来看，任何被综述的系统都应接受基本的可用性启发式评估。论文应讨论：系统状态的可见性（Visibility of System Status）如何？系统与用户现实世界的匹配程度（Match between System and Real World）如何？错误预防（Error Prevention）机制是否到位？建议加入一个表格，用10条可用性启发式原则对照评估主要系统的用户体验设计。"
    },

    # Group 11: Computer Graphics & Visualization (graphics)
    {
        "name": "Pat Hanrahan",
        "chinese_name": "",
        "role": "图灵奖得主 · GPU 计算与渲染先驱",
        "category": "graphics",
        "focus": "GPU 并行计算、渲染管线与数据可视化系统",
        "default_score": 9,
        "default_critique": "现代计算的核心是并行性（Parallelism）。论文讨论的大规模数据处理方法应深入分析其在 GPU 架构上的映射方式：内存合并访问（Memory Coalescing）是否高效？Warp 占用率（Occupancy）如何？算法是计算密集型（Compute-bound）还是带宽密集型（Bandwidth-bound）？建议增加一节关于算法在 GPU 执行模型下性能特征的系统性分析。"
    },
    {
        "name": "Jim Blinn",
        "chinese_name": "",
        "role": "计算机图形学数学基础先驱",
        "category": "graphics",
        "focus": "图形学数学基础、几何变换与物理模型",
        "default_score": 8,
        "default_critique": "数学公式不仅是正确的，更应该是优美的。论文中的数学推导需要更多的几何直觉（Geometric Intuition）。不应仅仅罗列公式，而应该用图形化的方式展示每个公式背后的几何含义。我建议对关键公式增加图示化的解释——让读者不仅会算，更能'看见'公式在做什么。"
    },

    # Group 12: Robotics & Embodied AI (robotics)
    {
        "name": "Rodney Brooks",
        "chinese_name": "",
        "role": "行为机器人学之父 · 具身智能先驱",
        "category": "robotics",
        "focus": "具身智能、感知-行动耦合与包容架构",
        "default_score": 8,
        "default_critique": "脱离物理世界的纯粹符号推理不是真正的智能。如果论文涉及智能系统，必须讨论它们与物理环境的交互方式。智能体（Agent）的感知-认知-行动回路（Perception-Cognition-Action Loop）是否闭合？系统是否能在现实世界中实时运作，而非仅在离线数据集上表现良好？建议从包容架构（Subsumption Architecture）的视角审视：各层次的行为是否能在不依赖上层的情况下独立运作？"
    },
    {
        "name": "Marc Raibert",
        "chinese_name": "",
        "role": "Boston Dynamics 创始人 · 动态控制先驱",
        "category": "robotics",
        "focus": "动态稳定性、物理仿真与真实世界鲁棒性",
        "default_score": 8,
        "default_critique": "算法必须在真实世界中经受物理定律的考验。论文中的系统评估应明确讨论：仿真结果在多大程度上能迁移到现实世界（Sim-to-Real Transfer）？传感器噪声和执行器饱和对算法稳定性有何影响？任何不能在实际物理约束下——包括摩擦、惯性、延迟和不确定性——稳定运行的方案，其价值都是有限的。建议增加对物理鲁棒性的专门讨论。"
    },

    # Group 13: Bioinformatics (bioinfo)
    {
        "name": "David Haussler",
        "chinese_name": "",
        "role": "计算基因组学先驱 · 统计学习在生物学中的应用专家",
        "category": "bioinfo",
        "focus": "统计基因组学、隐马尔可夫模型与生物序列分析",
        "default_score": 8,
        "default_critique": "当计算方法应用于生物数据时，必须尊重生物学的底层机制。论文中的技术评估应与生物学真实数据（Ground Truth）进行验证，如进化保守性（Evolutionary Conservation）和实验验证的功能注释。不应仅以计算指标（如 AUC、F1-score）作为唯一评价标准。建议增加一节讨论计算方法如何与生物学实验验证形成闭环，确保计算预测具有生物学可解释性（Biological Plausibility）。"
    },
]

CATEGORY_MAP = {
    "all": "全部专家",
    "turing": "图灵导师",
    "aiml": "AI/机器学习",
    "nlpcv": "NLP/视觉",
    "sys": "系统与数据库",
    "theory": "安全与理论",
    "writing": "学术写作",
    "industry": "工业领袖",
    "se": "软件工程",
    "pl": "编程语言",
    "hci": "人机交互",
    "graphics": "图形与可视化",
    "robotics": "机器人与具身智能",
    "bioinfo": "生物信息学"
}

def normalize_name(name):
    # Strip parenthetical parts, e.g. "Andrew Ng (吴恩达)" -> "andrew ng"
    name = re.sub(r'\(.*?\)', '', name)
    name = name.split('/')[0] # handle split names if any
    # Replace underscores (from file naming) with spaces
    name = name.replace('_', ' ')
    return name.strip().lower()

def load_reviews():
    reviews = {}
    reviews_dir = "output/reviews"
    if os.path.exists(reviews_dir) and os.path.isdir(reviews_dir):
        for filename in os.listdir(reviews_dir):
            if filename.endswith(".md") and "_cross" not in filename and "_final" not in filename:
                expert_name_from_file = filename[:-3] # remove .md
                filepath = os.path.join(reviews_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                
                # Parse weighted total score (prefer structured format)
                score_match = re.search(r'(?:Weighted Total|\*\*Weighted Total\*\*)\s*\|?\s*\*\*(\d+(?:\.\d+)?)\*\*', content)
                if not score_match:
                    score_match = re.search(r'(?:[Ss]core|评分|得分)\s*[:：]?\s*(\d+(?:\.\d+)?)', content)
                score = float(score_match.group(1)) if score_match else None

                # Parse dimension scores
                dim_scores = {}
                for dim in ['Technical Depth', 'Coverage & Taxonomy', 'Clarity & Writing',
                            'Novelty & Insight', 'Experimental Rigor', 'Citation Completeness']:
                    dim_match = re.search(rf'{re.escape(dim)}\s*\|\s*(\d+(?:\.\d+)?)', content, re.IGNORECASE)
                    if dim_match:
                        dim_scores[dim] = float(dim_match.group(1))

                # Parse verdict
                verdict_match = re.search(r'### Verdict\n?\s*(.+?)(?:\n|$)', content)
                verdict = verdict_match.group(1).strip() if verdict_match else None

                # Parse strengths and weaknesses
                strengths = []
                weaknesses = []
                in_strengths = False
                in_weaknesses = False
                for line in content.split('\n'):
                    if '### Major Strengths' in line:
                        in_strengths = True
                        in_weaknesses = False
                        continue
                    elif '### Major Weaknesses' in line:
                        in_strengths = False
                        in_weaknesses = True
                        continue
                    elif line.startswith('###') or line.startswith('##'):
                        in_strengths = False
                        in_weaknesses = False
                    if in_strengths and line.strip().startswith(('1.', '2.', '3.')):
                        strengths.append(re.sub(r'^\d+\.\s*', '', line).strip())
                    if in_weaknesses and line.strip().startswith(('1.', '2.', '3.')):
                        weaknesses.append(re.sub(r'^\d+\.\s*', '', line).strip())

                # Parse critique (the rest of the text, removing headers)
                critique = content
                critique = re.sub(r'^#.*$', '', critique, flags=re.MULTILINE)
                critique = re.sub(r'(?:[Ss]core|评分|得分)\s*[:：]?\s*\d+(?:\.\d+)?', '', critique)
                critique = re.sub(r'\*\*Weighted Total\*\*\s*\|.*', '', critique)
                critique = critique.strip()

                reviews[normalize_name(expert_name_from_file)] = {
                    "score": score,
                    "critique": critique,
                    "dim_scores": dim_scores if dim_scores else None,
                    "verdict": verdict,
                    "strengths": strengths if strengths else None,
                    "weaknesses": weaknesses if weaknesses else None
                }
    return reviews


def load_final_verdicts():
    """Load final verdict files from output/reviews/*_final.md"""
    verdicts = {}
    comments = {}
    reviews_dir = "output/reviews"
    if os.path.exists(reviews_dir) and os.path.isdir(reviews_dir):
        for fname in os.listdir(reviews_dir):
            if fname.endswith("_final.md"):
                name = fname.replace("_final.md", "")
                fpath = os.path.join(reviews_dir, fname)
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read()
                # Parse verdict by finding header line then reading next non-empty line
                lines = content.split('\n')
                verdict = None
                for i, line in enumerate(lines):
                    stripped = line.strip().lower()
                    # Only match ### headers (not ## document titles)
                    if stripped.startswith('###') and ('final verdict' in stripped or '最终裁决' in stripped or '终审结论' in stripped):
                        # Look forward for next non-empty, non-header lines (skip blank lines)
                        candidate_lines = []
                        for j in range(i + 1, min(i + 8, len(lines))):
                            nl = lines[j].strip()
                            if nl and not nl.startswith('#'):
                                candidate_lines.append(nl)
                        # First try to find a standalone bold verdict line
                        for cl in candidate_lines:
                            cl_stripped = cl.strip('*').strip()
                            if cl_stripped and any(kw in cl_stripped.lower() for kw in ['accept', 'minor revision', 'major revision', 'reject', '建议大修', '建议小修', '修改后录用', '建议接收', '有条件接收']):
                                verdict = cl_stripped[:80]  # Take first 80 chars
                                break
                        # If no standalone line found, scan paragraphs for verdict signal
                        if not verdict:
                            for cl in candidate_lines:
                                cl_lower = cl.lower()
                                if 'accept with minor' in cl_lower or '修改后录用' in cl or '有条件接收' in cl:
                                    verdict = 'Accept with minor revisions'
                                    break
                                elif 'major revision' in cl_lower or '建议大修' in cl:
                                    verdict = 'Major revision required'
                                    break
                                elif '建议拒稿' in cl or 'reject' in cl_lower:
                                    verdict = 'Reject'
                                    break
                                elif '建议接收' in cl or '直接接收' in cl or 'accept as-is' in cl_lower:
                                    verdict = 'Accept'
                                    break
                        break
                assessment = ""
                assess_match = re.search(r'###\s*(?:Revision Assessment|修订评价)\s*\n(.*?)(?=\n###|\n---|\Z)', content, re.DOTALL)
                if assess_match:
                    assessment = assess_match.group(0).strip()
                verdicts[normalize_name(name)] = verdict
                comments[normalize_name(name)] = assessment
    return verdicts, comments


def generate_html(paper_title, date_str):
    loaded = load_reviews()
    final_verdicts, final_comments = load_final_verdicts()

    # Fallback: directly map final verdicts for experts with Chinese names
    # where normalize_name may not match due to Chinese/English name differences
    for key, name_candidates in [
        ("zhi hua zhou", ["周志华", "zhi-hua zhou"]),
        ("simon peyton jones", ["simon peyton jones"]),
    ]:
        if key in final_verdicts:
            for alt in name_candidates:
                if alt not in final_verdicts:
                    final_verdicts[alt] = final_verdicts[key]

    compiled_reviews = []
    total_score = 0
    valid_scores_count = 0
    score_distribution = {i: 0 for i in range(1, 11)}
    
    for exp in EXPERTS_DATA:
        norm_name = normalize_name(exp["name"])
        score = exp["default_score"]
        critique = exp["default_critique"]
        
        # If there is a loaded review matching this expert, overwrite default values
        matched_key = None
        for key in loaded:
            if key in norm_name or norm_name in key:
                matched_key = key
                break
            # Also extract English name from parenthetical for Chinese-named experts
            paren_match = re.search(r'\(([^)]+)\)', exp["name"])
            if paren_match:
                en_name = normalize_name(paren_match.group(1))
                if key in en_name or en_name in key:
                    matched_key = key
                    break
                
        if matched_key:
            custom_data = loaded[matched_key]
            if custom_data["score"] is not None:
                score = custom_data["score"]
            if custom_data["critique"]:
                critique = custom_data["critique"]
            verdict = custom_data.get("verdict")
            dim_scores = custom_data.get("dim_scores")
            strengths = custom_data.get("strengths")
            weaknesses = custom_data.get("weaknesses")

            final_v = final_verdicts.get(norm_name) if matched_key else None
            final_c = final_comments.get(norm_name) if matched_key else None

            compiled_reviews.append({
                "name": exp["name"] + (f" ({exp['chinese_name']})" if exp["chinese_name"] else ""),
                "role": exp["role"],
                "category": exp["category"],
                "focus": exp["focus"],
                "score": score,
                "critique": critique,
                "verdict": verdict,
                "final_verdict": final_v,
                "final_comment": final_c,
                "dim_scores": dim_scores,
                "strengths": strengths,
                "weaknesses": weaknesses
            })

            total_score += score
            valid_scores_count += 1
            rounded_score = int(round(score))
            if rounded_score in score_distribution:
                score_distribution[rounded_score] += 1
        # else: no review file for this expert, skip entirely
            
    avg_score = total_score / valid_scores_count if valid_scores_count > 0 else 0

    # Compute initial verdict distribution
    iv_counts = {"accept": 0, "minor": 0, "major": 0, "reject": 0, "unknown": 0}
    for r in compiled_reviews:
        iv = (r.get("verdict") or "").lower()
        if "reject" in iv:
            iv_counts["reject"] += 1
        elif "major" in iv:
            iv_counts["major"] += 1
        elif "minor" in iv:
            iv_counts["minor"] += 1
        elif "accept" in iv:
            iv_counts["accept"] += 1
        else:
            iv_counts["unknown"] += 1
    iv_total = sum(iv_counts.values())
    # Initial verdict display
    iv_display_html = ""
    if iv_total > 0:
        iv_display_html = '<span style="font-size:1rem;display:flex;gap:0.8rem;flex-wrap:wrap">'
        if iv_counts["accept"] > 0:
            iv_display_html += f'<span style="color:var(--accent-green)">✓{iv_counts["accept"]}</span>'
        if iv_counts["minor"] > 0:
            iv_display_html += f'<span style="color:var(--accent-green);opacity:0.7">~{iv_counts["minor"]}</span>'
        if iv_counts["major"] > 0:
            iv_display_html += f'<span style="color:var(--accent-yellow)">!{iv_counts["major"]}</span>'
        if iv_counts["reject"] > 0:
            iv_display_html += f'<span style="color:var(--accent-red)">✗{iv_counts["reject"]}</span>'
        iv_display_html += '</span>'
    else:
        iv_display_html = '<span style="color:var(--text-muted);font-size:0.9rem">无</span>'

    # Compute final verdict distribution
    fv_counts = {"accept": 0, "minor": 0, "major": 0, "reject": 0, "unknown": 0}
    for r in compiled_reviews:
        fv = (r.get("final_verdict") or "").lower()
        if "reject" in fv:
            fv_counts["reject"] += 1
        elif "major" in fv:
            fv_counts["major"] += 1
        elif "minor" in fv:
            fv_counts["minor"] += 1
        elif "accept" in fv:
            fv_counts["accept"] += 1
        else:
            fv_counts["unknown"] += 1
    fv_total = sum(fv_counts.values())
    if fv_total > 0:
        acc_pct = (fv_counts["accept"] + fv_counts["minor"]) / fv_total
        if fv_counts["accept"] == fv_total:
            verdict_text, verdict_color = "直接录用", "var(--accent-green)"
        elif fv_counts["reject"] > 0 and fv_counts["reject"] >= fv_total * 0.3:
            verdict_text, verdict_color = "建议拒稿", "var(--accent-red)"
        elif acc_pct >= 0.6:
            verdict_text, verdict_color = "修改后录用", "var(--accent-green)"
        elif fv_counts["major"] >= fv_total * 0.5:
            verdict_text, verdict_color = "大幅修改后重审", "var(--accent-yellow)"
        else:
            verdict_text, verdict_color = "需进一步修改", "var(--accent-yellow)"
    else:
        verdict_text, verdict_color = "待定", "var(--text-muted)"

    # HTML components
    # Distribution Chart SVG
    max_count = max(score_distribution.values()) if score_distribution.values() else 1
    svg_bars = ""
    for score_val in range(1, 11):
        count = score_distribution[score_val]
        height = (count / max_count) * 80 if max_count > 0 else 0
        x = (score_val - 1) * 35 + 25
        y = 90 - height
        bar_color = "var(--accent-red)" if score_val <= 4 else ("var(--accent-yellow)" if score_val <= 7 else "var(--accent-green)")
        svg_bars += f"""
        <g class="bar-group" data-score="{score_val}" data-count="{count}">
          <rect x="{x}" y="{y}" width="22" height="{height}" fill="{bar_color}" rx="3" opacity="0.85">
            <title>评分 {score_val}: {count}人</title>
          </rect>
          <text x="{x + 11}" y="105" fill="var(--text-muted)" font-size="10" text-anchor="middle">{score_val}</text>
          {f'<text x="{x + 11}" y="{y - 5}" fill="white" font-size="10" font-weight="600" text-anchor="middle">{count}</text>' if count > 0 else ''}
        </g>
        """

    # Category counts
    cat_counts = {cat: 0 for cat in CATEGORY_MAP}
    for r in compiled_reviews:
        cat_counts[r["category"]] += 1
        
    tab_buttons = f'<button class="tab-btn active" onclick="filterCategory(\'all\')">全部专家 ({len(compiled_reviews)})</button>'
    for cat_code, cat_name in CATEGORY_MAP.items():
        if cat_code == "all":
            continue
        count = cat_counts[cat_code]
        tab_buttons += f'\n      <button class="tab-btn" onclick="filterCategory(\'{cat_code}\')">{cat_name} ({count})</button>'

    cards_html = ""
    for idx, r in enumerate(compiled_reviews):
        score_class = "high" if r["score"] >= 8 else ("mid" if r["score"] >= 5 else "low")
        verdict_badge = ""
        if r.get("verdict"):
            v = r["verdict"]
            if "Accept as-is" in v or "Accept with minor" in v:
                v_class = "verdict-accept"
            elif "Major revision" in v:
                v_class = "verdict-major"
            elif "Reject" in v:
                v_class = "verdict-reject"
            else:
                v_class = "verdict-unknown"
            verdict_badge = f'<span class="verdict-badge {v_class}">{v}</span>'

        fv_badge = ""
        if r.get("final_verdict"):
            fv = r["final_verdict"].lower()
            if "reject" in fv or "拒稿" in fv:
                fv_cls = "verdict-reject"
            elif "major" in fv or "大修" in fv:
                fv_cls = "verdict-major"
            elif "minor" in fv or "小修" in fv:
                fv_cls = "verdict-accept"
            else:
                fv_cls = "verdict-accept"
            fv_short = fv.replace("Accept with minor revisions", "终审:小修").replace("Major revision required", "终审:大修").replace("Accept as-is", "终审:接收").replace("Reject", "终审:拒稿")
            fv_badge = f'<span class="verdict-badge {fv_cls}" style="font-size:0.8rem">{fv_short}</span>'

        cards_html += f"""
      <div class="review-card" data-cat="{r["category"]}" id="expert-card-{idx}">
        <div class="card-header">
          <div class="expert-info">
            <span class="expert-name">{r["name"]}</span>
            <span class="expert-role">{r["role"]}</span>
          </div>
          <div class="card-badges">
            {verdict_badge}{fv_badge}
            <span class="score-badge {score_class}">{r["score"]} / 10</span>
          </div>
        </div>
        <div class="focus-area">🔬 指导重点: {r["focus"]}</div>
        <p class="critique-text">{r["critique"]}</p>
      </div>"""

    # Final verdict distribution display
    fv_display_html = ""
    if fv_total > 0:
        fv_display_html = '<span style="font-size:1rem;display:flex;gap:0.8rem;flex-wrap:wrap">'
        if fv_counts["accept"] > 0:
            fv_display_html += f'<span style="color:var(--accent-green)">✓接收 {fv_counts["accept"]}</span>'
        if fv_counts["minor"] > 0:
            fv_display_html += f'<span style="color:var(--accent-green);opacity:0.7">~小修 {fv_counts["minor"]}</span>'
        if fv_counts["major"] > 0:
            fv_display_html += f'<span style="color:var(--accent-yellow)">!大修 {fv_counts["major"]}</span>'
        if fv_counts["reject"] > 0:
            fv_display_html += f'<span style="color:var(--accent-red)">✗拒稿 {fv_counts["reject"]}</span>'
        fv_display_html += '</span>'
    else:
        fv_display_html = '<span style="color:var(--text-muted);font-size:0.9rem">待专家终审</span>'

    # Complete HTML content
    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>专家评审委员会决议 - 综述泰斗 (zstd)</title>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-color: #08090d;
      --panel-bg: rgba(17, 20, 30, 0.75);
      --border-color: rgba(255, 255, 255, 0.08);
      --text-main: #f3f4f6;
      --text-muted: #9ca3af;
      
      --accent-green: #10b981;
      --accent-green-bg: rgba(16, 185, 129, 0.12);
      --accent-yellow: #f59e0b;
      --accent-yellow-bg: rgba(245, 158, 11, 0.12);
      --accent-red: #ef4444;
      --accent-red-bg: rgba(239, 68, 68, 0.12);
      
      --glow-purple: rgba(139, 92, 246, 0.25);
      --glow-blue: rgba(59, 130, 246, 0.25);
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background-color: var(--bg-color);
      color: var(--text-main);
      font-family: 'Outfit', 'Segoe UI', system-ui, -apple-system, sans-serif;
      line-height: 1.6;
      padding: 2.5rem 1.5rem;
      min-height: 100vh;
      background-image: 
        radial-gradient(circle at 10% 20%, var(--glow-purple) 0%, transparent 45%),
        radial-gradient(circle at 90% 80%, var(--glow-blue) 0%, transparent 45%);
      background-attachment: fixed;
    }}

    .container {{
      max-width: 1200px;
      margin: 0 auto;
    }}

    /* Header Panel */
    header {{
      background: var(--panel-bg);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid var(--border-color);
      border-radius: 24px;
      padding: 2.5rem;
      margin-bottom: 2.5rem;
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5);
    }}

    .header-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 1.5rem;
      margin-bottom: 2rem;
    }}

    .header-title-area {{
      flex: 1;
      min-width: 300px;
    }}

    .header-tag {{
      display: inline-block;
      background: linear-gradient(135deg, #8b5cf6, #3b82f6);
      color: white;
      font-size: 0.75rem;
      font-weight: 700;
      padding: 0.3rem 0.9rem;
      border-radius: 30px;
      text-transform: uppercase;
      letter-spacing: 1.5px;
      margin-bottom: 1rem;
      box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3);
    }}

    h1 {{
      font-size: 2.2rem;
      font-weight: 700;
      line-height: 1.3;
      background: linear-gradient(135deg, #ffffff 30%, #a5b4fc 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 0.6rem;
    }}

    .paper-title {{
      font-size: 1.15rem;
      color: var(--text-muted);
      font-style: italic;
      border-left: 3px solid #6366f1;
      padding-left: 1rem;
      margin-top: 0.5rem;
    }}

    /* Distribution chart container */
    .chart-container {{
      background: rgba(0, 0, 0, 0.25);
      border: 1px solid var(--border-color);
      border-radius: 16px;
      padding: 1rem 1.5rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      width: 400px;
      max-width: 100%;
    }}

    .chart-title {{
      font-size: 0.8rem;
      color: var(--text-muted);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 0.5rem;
      align-self: flex-start;
    }}

    /* Dashboard Stats Grid */
    .dashboard-stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 1.5rem;
      border-top: 1px solid var(--border-color);
      padding-top: 2rem;
    }}

    .stat-card {{
      display: flex;
      flex-direction: column;
      background: rgba(255, 255, 255, 0.02);
      padding: 1.2rem;
      border-radius: 16px;
      border: 1px solid rgba(255, 255, 255, 0.03);
    }}

    .stat-label {{
      font-size: 0.8rem;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 0.5rem;
    }}

    .stat-value {{
      font-size: 1.8rem;
      font-weight: 700;
      color: white;
    }}

    .stat-value.score {{
      background: linear-gradient(135deg, #10b981, #60a5fa);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}

    /* Search and Filter Area */
    .controls-panel {{
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
      margin-bottom: 2.5rem;
    }}

    .search-wrapper {{
      position: relative;
      width: 100%;
    }}

    .search-input {{
      width: 100%;
      background: var(--panel-bg);
      border: 1px solid var(--border-color);
      padding: 1.1rem 1.5rem 1.1rem 3rem;
      border-radius: 50px;
      color: white;
      font-size: 1rem;
      font-family: inherit;
      outline: none;
      transition: all 0.3s ease;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
    }}

    .search-input:focus {{
      border-color: #6366f1;
      box-shadow: 0 4px 24px rgba(99, 102, 241, 0.15);
      background: rgba(17, 20, 30, 0.9);
    }}

    .search-icon {{
      position: absolute;
      left: 1.2rem;
      top: 50%;
      transform: translateY(-50%);
      color: var(--text-muted);
      pointer-events: none;
    }}

    /* Navigation Tabs */
    .tabs-nav {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.6rem;
      border-bottom: 1px solid var(--border-color);
      padding-bottom: 1.2rem;
    }}

    .tab-btn {{
      background: transparent;
      border: 1px solid var(--border-color);
      color: var(--text-muted);
      padding: 0.6rem 1.2rem;
      border-radius: 30px;
      cursor: pointer;
      font-size: 0.85rem;
      font-weight: 500;
      transition: all 0.2s ease;
    }}

    .tab-btn:hover {{
      border-color: rgba(255, 255, 255, 0.2);
      color: white;
      background: rgba(255, 255, 255, 0.02);
    }}

    .tab-btn.active {{
      background: white;
      border-color: white;
      color: var(--bg-color);
      font-weight: 600;
      box-shadow: 0 4px 14px rgba(255, 255, 255, 0.2);
    }}

    /* Reviews Grid Layout */
    .reviews-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 1.5rem;
    }}

    .review-card {{
      background: var(--panel-bg);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border: 1px solid var(--border-color);
      border-radius: 20px;
      padding: 1.8rem;
      display: flex;
      flex-direction: column;
      transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
    }}

    .review-card:hover {{
      transform: translateY(-4px);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.4);
      border-color: rgba(99, 102, 241, 0.3);
    }}

    .card-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 1.2rem;
      border-bottom: 1px solid var(--border-color);
      padding-bottom: 1rem;
      gap: 1rem;
    }}

    .expert-info {{
      display: flex;
      flex-direction: column;
      flex: 1;
    }}

    .expert-name {{
      font-size: 1.2rem;
      font-weight: 600;
      color: white;
      margin-bottom: 0.2rem;
    }}

    .expert-role {{
      font-size: 0.8rem;
      color: var(--text-muted);
    }}

    .score-badge {{
      font-size: 0.95rem;
      font-weight: 700;
      padding: 0.4rem 0.8rem;
      border-radius: 10px;
      white-space: nowrap;
      text-align: center;
    }}

    .score-badge.high {{
      background: var(--accent-green-bg);
      color: var(--accent-green);
      border: 1px solid rgba(16, 185, 129, 0.2);
    }}

    .score-badge.mid {{
      background: var(--accent-yellow-bg);
      color: var(--accent-yellow);
      border: 1px solid rgba(245, 158, 11, 0.2);
    }}

    .score-badge.low {{
      background: var(--accent-red-bg);
      color: var(--accent-red);
      border: 1px solid rgba(239, 68, 68, 0.2);
    }}

    .card-badges {{
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 0.4rem;
    }}

    .verdict-badge {{
      font-size: 0.72rem;
      font-weight: 600;
      padding: 0.2rem 0.6rem;
      border-radius: 6px;
      white-space: nowrap;
      text-align: center;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .verdict-badge.verdict-accept {{
      background: var(--accent-green-bg);
      color: var(--accent-green);
      border: 1px solid rgba(16, 185, 129, 0.3);
    }}

    .verdict-badge.verdict-major {{
      background: var(--accent-yellow-bg);
      color: var(--accent-yellow);
      border: 1px solid rgba(245, 158, 11, 0.3);
    }}

    .verdict-badge.verdict-reject {{
      background: var(--accent-red-bg);
      color: var(--accent-red);
      border: 1px solid rgba(239, 68, 68, 0.3);
    }}

    .focus-area {{
      font-size: 0.82rem;
      color: #a5b4fc;
      margin-bottom: 1rem;
      font-weight: 600;
      background: rgba(99, 102, 241, 0.08);
      padding: 0.3rem 0.7rem;
      border-radius: 6px;
      display: inline-block;
      width: fit-content;
    }}

    .critique-text {{
      font-size: 0.92rem;
      color: #d1d5db;
      line-height: 1.7;
      text-align: justify;
      flex: 1;
    }}

    /* Utility classes */
    .hidden {{
      display: none !important;
    }}

    .highlight {{
      background-color: rgba(245, 158, 11, 0.3);
      color: white;
      border-radius: 2px;
      padding: 0 2px;
    }}

    @media (max-width: 900px) {{
      .header-top {{
        flex-direction: column;
      }}
      .chart-container {{
        width: 100%;
      }}
    }}

    @media (max-width: 600px) {{
      body {{
        padding: 1.5rem 0.8rem;
      }}
      header {{
        padding: 1.5rem;
      }}
      h1 {{
        font-size: 1.7rem;
      }}
      .reviews-grid {{
        grid-template-columns: 1fr;
      }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="header-top">
        <div class="header-title-area">
          <div class="header-tag">综述泰斗 (zstd) 决议</div>
          <h1>学术评审委员会综合决议书</h1>
          <div class="paper-title">关于: 《{paper_title}》</div>
        </div>
        
        <div class="chart-container">
          <span class="chart-title">委员会评分分布</span>
          <svg width="370" height="115" viewBox="0 0 370 115">
            <line x1="20" y1="90" x2="360" y2="90" stroke="var(--border-color)" stroke-width="1"/>
            {svg_bars}
          </svg>
        </div>
      </div>
      
      <div class="dashboard-stats">
        <div class="stat-card">
          <span class="stat-label">综合评定均分</span>
          <span class="stat-value score">{avg_score:.2f} / 10</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">参与评审专家总数</span>
          <span class="stat-value">{valid_scores_count} 位</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">初审意见分布</span>
          <span class="stat-value" style="font-size: 1.2rem; line-height: 1.6;">{iv_display_html}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">终审结论</span>
          <span class="stat-value" style="color: {verdict_color};">{verdict_text}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">终审意见分布</span>
          <span class="stat-value" style="font-size: 1.2rem; line-height: 1.6;">{fv_display_html}</span>
        </div>
      </div>
    </header>

    <div class="controls-panel">
      <div class="search-wrapper">
        <svg class="search-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="11" cy="11" r="8"></circle>
          <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
        </svg>
        <input type="text" class="search-input" id="searchBox" placeholder="搜索专家姓名、头衔或评审意见关键字..." oninput="handleSearchAndFilter()">
      </div>

      <div class="tabs-nav" id="categoryTabs">
        {tab_buttons}
      </div>
    </div>

    <div class="reviews-grid" id="reviewsContainer">
      {cards_html}
    </div>
  </div>

  <script>
    let activeCategory = 'all';
    
    function filterCategory(category) {{
      activeCategory = category;
      
      // Update active tab style
      const buttons = document.querySelectorAll('.tab-btn');
      buttons.forEach(btn => btn.classList.remove('active'));
      
      // Find the button with the correct onclick
      const targetBtn = Array.from(buttons).find(btn => btn.getAttribute('onclick').includes(`'${{category}}'`));
      if (targetBtn) {{
        targetBtn.classList.add('active');
      }}

      handleSearchAndFilter();
    }}

    function handleSearchAndFilter() {{
      const searchQuery = document.getElementById('searchBox').value.toLowerCase().trim();
      const cards = document.querySelectorAll('.review-card');
      
      cards.forEach(card => {{
        const cardCategory = card.getAttribute('data-cat');
        const nameText = card.querySelector('.expert-name').textContent.toLowerCase();
        const roleText = card.querySelector('.expert-role').textContent.toLowerCase();
        const focusText = card.querySelector('.focus-area').textContent.toLowerCase();
        const critiqueText = card.querySelector('.critique-text').textContent.toLowerCase();
        
        const matchesCategory = (activeCategory === 'all' || cardCategory === activeCategory);
        const matchesSearch = !searchQuery || 
                              nameText.includes(searchQuery) || 
                              roleText.includes(searchQuery) || 
                              focusText.includes(searchQuery) || 
                              critiqueText.includes(searchQuery);
                              
        if (matchesCategory && matchesSearch) {{
          card.classList.remove('hidden');
          // Optional: highlight matching text in the critique
          highlightText(card.querySelector('.critique-text'), searchQuery);
        }} else {{
          card.classList.add('hidden');
        }}
      }});
    }}
    
    function highlightText(element, query) {{
      const originalText = element.textContent;
      if (!query) {{
        element.innerHTML = originalText;
        return;
      }}
      
      const regex = new RegExp(`(${{escapeRegExp(query)}})`, 'gi');
      element.innerHTML = originalText.replace(regex, '<span class="highlight">$1</span>');
    }}
    
    function escapeRegExp(string) {{
      return string.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&');
    }}
  </script>
</body>
</html>
"""
    return html_content, len(compiled_reviews)

def main():
    paper_title = "A Survey of Machine Learning-Enhanced Cache Replacement Policies in Database Systems"
    
    # Try to load paper title dynamically from output/survey_paper.md if it exists
    if os.path.exists("output/survey_paper.md"):
        try:
            with open("output/survey_paper.md", "r", encoding="utf-8") as f:
                first_line = f.readline().strip()
                if first_line.startswith("# "):
                    paper_title = first_line[2:].strip()
        except Exception as e:
            print(f"Warning: Could not parse paper title from output/survey_paper.md: {e}")
            
    import datetime
    date_str = datetime.date.today().strftime("%Y-%m-%d")
    
    html, expert_count = generate_html(paper_title, date_str)

    output_path = "output/expert_reviews.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Successfully generated visual review dashboard with {expert_count} experts at: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    main()
