# 下沉广场排水论文的三套目录

样本选自 [COMAP 2024 MCM 官方 Outstanding 名单](https://www.contest.comap.com/undergraduate/contests/mcm/contests/2024/results/)。逐篇对照[公开论文集](https://github.com/haiziyao/MCMICM)的摘要与目录，A 题关注动力系统，B 题关注预测和设备选择，C 题补充面向决策者的写法。以下分析限于这十篇的结构，不能据此推断获奖原因。

| 题号与原文 PDF | 论文主题 | 结构观察 | 在本题中的用法 |
|---|---|---|---|
| [A · 2400996](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/A/student%20paper/2400996.pdf) | 七鳃鳗性别适应 | 建模准备、建模、应用、评价分开 | 水量守恒只推导一次 |
| [A · 2405424](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/A/student%20paper/2405424.pdf) | 七鳃鳗生存机制 | 解题后安排合理性和敏感性检验，再讨论局限 | 把误差检验与裕度分析分开 |
| [A · 2407093](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/A/student%20paper/2407093.pdf) | 七鳃鳗与环境 | 共享模型后合并任务 1 和 4、2 和 3 | 第二、三问共享泵容量下界证明 |
| [A · 2424371](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/A/student%20paper/2424371.pdf) | 性别比例与生态稳定性 | 假设附理由，两个模型后再作扩展 | 解释瞬时汇流和水泵恒流的适用范围 |
| [A · 2425397](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/A/student%20paper/2425397.pdf) | 分龄种群动力学 | 一个生态模型接四个任务章节 | 保留三问编号，避免重复方程 |
| [B · 2407038](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/B/student%20paper/2407038.pdf) | 深海救援 | 轨迹预测、设备配置、搜索按决策顺序展开 | 先算水深，再选设备，最后评估控制策略 |
| [B · 2411570](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/B/student%20paper/2411570.pdf) | 潜水器定位 | 模型扩展后集中汇报结果，再做敏感性分析 | 用总表对比两套建设方案 |
| [B · 2419984](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/B/student%20paper/2419984.pdf) | 快速定位与搜索 | 前三问各自合并建模与求解，第四问扩展 | 每问就地给结论和验证表 |
| [B · 2425792](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/B/student%20paper/2425792.pdf) | 流体动力学与卡尔曼滤波定位 | 任务标题写明方法，误差与敏感性并列 | 突出启停事件定位和独立积分检验 |
| [C · 2401298](https://raw.githubusercontent.com/haiziyao/MCMICM/HEAD/2024/C/student%20paper/2401298.pdf) | 网球比赛势头 | 按问题组织推断，模型分析后附备忘录 | 将不超过 200 词的校方建议独立列出 |

## 方案 A · 按三问展开（推荐）

适合评委逐项核对。参考 2425397、2419984 和 2401298。以下是建议的纸面页序，正文页码由模板从 1 重新起算。

| PDF 页 | 章节 | 内容 |
|---|---|---|
| 1 | Abstract and Keywords | 队员表、两项成本、调度不可能性与最小裕度 |
| 2 | Contents | 列到二级标题 |
| 3 | 1. Introduction, Assumptions and Notation | 问题目标、两项约束、假设依据与变量单位 |
| 4 | 2. Storage and Drainage Model | 2.1 Geometry and Water Balance · 2.2 Pump Switching · 2.3 Event Detection |
| 5–6 | 3. Problem 1. Existing Drainage | 3.1 Depth Curves and Seven Observations · 3.2 Peak Timing and Exceedance Duration · 3.3 Cumulative Discharge |
| 7 | 4. Problem 2. Least-Cost Baseline Design | 4.1 Discrete Search · 4.2 Feasibility, Cost and Optimality |
| 8–10 | 5. Problem 3. Design under Changed Conditions | 5.1 Twelve Stress Tests · 5.2 Why Rescheduling Fails · 5.3 Pump Capacity Bounds · 5.4 All Fifteen Tests and Cost Comparison |
| 11 | 6. Validation and Sensitivity | 6.1 Independent Integration and Mass Balance · 6.2 Pump Restarts and Safety Margins |
| 12 | 7. Limitations and Recommendation | 适用范围、200 词内建议、References |

若第 11 页拥挤，将独立积分误差表移到第 4 页，或把安全裕度成本表移到第 12 页紧邻建议。保留 0.074 与 0.076 平方米的反例。

## 方案 B · 按数学方法展开

参考 2400996、2405424、2407093 和 2424371。把两次优化写成同一个模型，只替换约束所覆盖的情景集合。适合突出证明，建议在结果表旁标明对应题号。

- Abstract and Keywords / Contents
1. Problem Definition, Assumptions and Notation
2. Hydraulic Model — Storage Geometry, Gravity Flow and Pump Hysteresis
3. Event-Based Integration — Threshold Crossings and Numerical Verification
4. Storm Timing — Peak Depth, Recovery and Exposure (Problem 1)
5. Discrete Optimization — Objective, Feasibility and Capacity Bounds (Problems 2–3)
6. Optimal Designs — Baseline, Schedule Impossibility and All-Scenario Costs
7. Sensitivity — Nonmonotonic Peaks and the Cost of Clearance
8. Limitations and Recommendation to the University
- References

## 方案 C · 按校方决策展开

参考 2407038、2411570、2425792 和 2401298。摘要先给 33,600 元与 67,500 元的适用条件。将数学依据放在每个决策旁，避免末尾堆放推导。

- Abstract and Keywords / Contents
1. Design Brief — Performance Limits and Construction Costs
2. Flood Diagnosis — Assumptions, Water Balance and Existing Risk
3. What Does the Baseline Upgrade Achieve?
4. Can Pump Scheduling Handle the Combined Storm?
5. Which Design Passes All Fifteen Tests?
6. How Much Is Extra Clearance Worth?
7. Verification, Limitations and Residual Risk
8. Recommendation to the University
- References

三套目录均以摘要、目录各一页及十页正文为预算。保留原题要求的七个时刻、12 项压力测试和 15 项新方案验证。参考论文仅用于研究组织方式，无须把这十篇全部列入排水论文的参考文献。
