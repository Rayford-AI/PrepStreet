# 研究日志：仓库完整性核查与论文框架结论（2026-08-02）

> 对仓库现状的一次系统核对，以及由此确定的三条写作框架结论。
> 所有数字均可在 `docs/experiments_v2_results.md`、
> `docs/results/alphaearth_external_validation.md`、
> `docs/results/ian_mapillary_matched_cv.md` 与 `paper/manuscript.md` 中复核。

## 一、完整性核查结论

**Milton 与 Ian 不是两套对称的完整实验，而是"主实验 + 多层外部验证"的
结构，且两者都已完成各自的角色。** `docs/results/README.md` 登记的全部
run 状态均为 Completed。

- **Milton（Horseshoe Beach）= 完整主实验。** 2,556 对双时相街景 +
  NHC AL142024 全套预报产品 + AlphaEarth/OSM/NSI/Census 上下文；
  流水线覆盖严重度分类（含 post-image oracle）、语义多标签、语义回归、
  街段决策效用（RQ3）、特征族置换重要性（RQ2）、生成实验
  （InstructPix2Pix + LPIPS/SSIM/语义一致性）。
- **Ian = 四层递进外部验证**：AlphaEarth-only 全量（0.5687，87.5%
  recovery，无偏 headline）→ 非街景全栈（hazard_alphaearth 0.5840）→
  Mapillary matched CV（与 Milton 同协议，86–93% recovery）→
  bootstrap 稳健性。Ian **没有**生成、语义多标签/回归、决策效用模块，
  pre-event 街景仅覆盖 886/4,078（约 22%）且偏向轻损区
  （Severe 欠代表约 19 pp）——引用子集结论必须附带 coverage bias 声明。
- **5.1 / Table 1（RQ1）自足可复现。** 表内全部数字有已提交出处
  （experiments_v2 + AlphaEarth 三行 + ResNet-50 0.659）；代码、特征表、
  `sample_alphaearth_embeddings.csv` 均在 git 中。唯一 git 外依赖：
  本地原始街景（Desktop 数据集目录）与本地 `outputs/`——**务必备份**。

## 二、核心结论的表述（一句话版本）

**灾前信息可恢复灾后街景评估 87–93% 的严重度判别力（两场飓风独立
验证）——街道级飓风损害在登陆之前就基本可预判。** 三层支撑：

1. 定量主张：最佳灾前模型 0.5987 = post oracle（0.6457）的 93%，且
   oracle 本身受标签噪声限制（端到端 ResNet-50 仅 0.659），灾前模型
   逼近的是数据集天花板。
2. 最强卖点：**AlphaEarth 单独即最强灾前输入**（0.5972，折间方差
   全表最小），超过街景（0.5635）与旧全栈（0.5694）——把结论从
   "可行"推向"可部署"（全球现成年度产品，免街景采集）。
3. 机制发现：预报产品价值是**尺度条件性的**（见下）。

写作纪律：0.59–0.65 的绝对 macro-F1 不高，全文说服力依赖
"recovery ratio + 标签噪声天花板"的**相对口径**——始终用相对表述，
不让读者盯绝对值。

## 三、hazard 特征的正确叙事（回应"风速风向当然重要"）

必须区分两个问题：

- **事件级（这场灾多严重）**：预报信息是决定性的，无可替代。
- **社区内排序（给定这场灾，谁更重）**：Table 1 回答的是这个。
  Horseshoe Beach 仅 1.4 km，48 个 hazard 列中 44 个为字面常数——
  常数无法区分同一条街上的两栋房子，判别力来自可见脆弱性线索。

关键证据对：**一旦空间范围大到预报变量真实变化，hazard 立即成为
最强灾前特征组之一**——Ian 跨西南佛州 128 个 block，
`hazard_alphaearth`（0.5840）是 Ian 最佳灾前栈。

**写作规则：`hazard 近乎随机（0.31）` 这句话永远不得单独出现，
必须与 Ian 的 hazard 结果成对出现**，表述为"预报信息的判别价值
取决于研究单元相对风场变化尺度的大小"。

当前设计未覆盖、应写入 limitation 的两点：
(a) 无跨强度实验——单事件内训练/评估，回答不了"换一场 Cat-2 损害
分布怎么变"，需多事件联合训练（future work）；
(b) 生成实验中风暴被编码为全局常数 prompt，目前不具备"调强度旋钮"
能力，但 hazard-as-condition 的接口在架构上已预留。

## 四、三事件结构是需要突出的优点

两场飓风 + 一场山火不是"1 + 2 个验证"，而是各自贡献不可替代的一角：

| 事件 | 灾种 | 空间尺度 | 角色 | 核心证据 |
| --- | --- | --- | --- | --- |
| Milton 2024 | 飓风 | 1.4 km 小镇 | 深度（全流水线唯一载体） | 92.5% recovery |
| Ian 2022 | 飓风 | 多社区 128 block | 可复制性 + 尺度维度 | 87.5% recovery |
| Eaton 2025 | 山火 | 街区 | 边界（诚实失败模式） | 70.4% recovery |

- "尺度条件性"发现**单靠任何一个事件都得不出来**——必须两场飓风对照。
- Eaton 的 70% 是方法适用边界的主动刻画；一个诚实报告的失败模式比
  第三个成功案例更能建立可信度。
- 建议：摘要/引言加一句总括（"在三个独立灾害事件上评估——两场飓风
  与一场山火——分别建立深度、跨事件可复制性与跨灾种边界"）；
  `alphaearth_external_validation.md` 的 Main Comparison 表可升级为正文表。

分寸：三角形三条边长度不同——Milton 全流水线、Ian 多层验证、Eaton
仅 AlphaEarth probe + Mapillary 子集。可写 "evaluated on three events"，
**不可写** "replicated the full framework on three events"。
