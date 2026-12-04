# model-training

**面向科学问题的模型训练 skill：把研究直觉变成可检验的模型与实验。**

为 Codex、Claude Code 等 AI 编程助手提供一套科学建模工作方法：复用已有知识，选择合适的表示与约束，设计实验，训练模型，并从结果中找到下一步。

适用于 **AI4S（AI for Science）** 中的动力学与物理模拟、化学与材料、生物医学、科学多模态。重点是科学问题如何建模和验证，常规 LLM 的 SFT、DPO 等专项训练可与其他工具配合使用。

[快速开始](#快速开始) · [使用示例](#使用示例) · [研究提示卡](references/research-prompts.md) · [案例](references/cases/README.md) · [参与贡献](CONTRIBUTING.md)

## 能帮研究者做什么

| 遇到的问题 | skill 引导的工作 | 得到什么 |
|---|---|---|
| 有一个科学 idea，不确定从哪里开始 | 拆分已知规律与待学习部分，比较表示、模型和基线 | 明确的建模路线与首个实验 |
| 想加入领域知识，不确定约束放在哪里 | 比较表示、架构、损失与输出约束，检查适用条件 | 约束方案及区分实验 |
| 新模块效果更差，不知道该放弃还是继续 | 追踪实现、信息传递、优化、组件交互与评估 | 有依据的归因与下一步决定 |
| 训练正常运行，指标却不可信 | 核验数据消费、参数更新、checkpoint 和评价计算 | 可复现的故障定位与修复 |
| 准备扩大训练或恢复实验 | 检查小规模结果、算力成本和恢复状态 | 有预算依据的训练计划与运行记录 |

## 快速开始

AI4S 版本目前在 [PR #3](https://github.com/LZJ-Developer/model-training-skill/pull/3)。从训练项目根目录运行以下命令，安装该分支：

```bash
git clone --branch codex/silent-training-contracts https://github.com/LZJ-Developer/model-training-skill.git .agents/skills/model-training
```

Claude Code 将末尾目录换为 `.claude/skills/model-training`。已有安装的更新、用户级安装与固定版本见 [安装指南](docs/installation.md)。

在助手中选择 `model-training`，然后描述当前问题：

```text
用 model-training 审查当前模型方案。
目标是预测新实验条件下的系统响应，已有数据、模型代码和一次基线结果。
请先识别最影响结论的假设，给出一个当前预算内最值得做的实验，
说明不同结果分别意味着什么。
```

Codex 可用 `$model-training`，Claude Code 可用 `/model-training` 显式调用。提供目标、现有材料和预算即可开始；执行训练时沿用项目的框架与环境。

## 这套 skill 的研究思路

**先决定在哪个空间里搜索。** 已知方程、几何结构、单位与领域关系，可以进入数据表示、模型结构或求解器。例如，已有动力学模型解释主要趋势时，可让网络学习剩余误差，而不是重新学习整个系统。

**让表示保留任务需要的信息。** 压得更小、重建得更像，都需要回到预测目标判断。杯壁反光对杯子分类可能是干扰，对材质估计却可能是线索；科学数据也需要根据目标决定保留什么。

**区分约束作用的位置。** 表示约束影响模型如何组织和使用信息；输出约束限定最终答案的范围。前者要检查是否过度贴合先验，后者要检查是否排除了真实可行的解。

**用实验区分失败原因。** 一次负结果可能来自 idea，也可能来自实现、信息丢失、优化不适配或评价错误。先找到有区分力的证据，再决定保留、改进、拒绝当前方案或暂缓判断。

这些思路整理成七张可直接使用的 [研究提示卡](references/research-prompts.md)：搜索空间、信息保留、计算分配、约束位置、目标错位、失败链诊断、消融归因。每张卡包含适用场景、提示词、预期产物与具体例子。

## 使用示例

### 从知识出发设计模型

```text
用 model-training 比较三条动力学建模路线：已知方程、纯数据模型、
已知方程加学习残差。目标是外推到新的参数区间。
请结合现有数据，选择基线、划分方式和第一个可区分路线的实验。
```

交付重点：模型需要学习的未知量、可比基线、外推评估和实验计划。

### 比较表示约束与输出约束

```text
用 model-training 分析当前守恒知识应加在表示空间、训练损失，
还是输出投影。请检查该知识成立的条件、可能误删的真实解，
并设计一个能区分这些方案的最小实验。
```

交付重点：约束适用范围、信息保留方式，以及不同结果对应的选择。

### 排查新模块的负结果

```text
用 model-training 排查新模块加入后指标变差的原因。
现有材料包括基线与新模型代码、日志和冻结预测，预算只够一次诊断。
请选择最有区分力的检查，再判断该改实现、改训练还是放弃当前方案。
```

交付重点：已有证据、竞争解释、优先检查和停止条件。

医学影像、分子预测与组学任务可按需使用 [生物医学指南](references/biomedical-tasks.md)。虚拟细胞扰动预测经验保留在 [案例包](references/cases/virtual-cell/README.md) 中。

## 一次排障试用

在一次**合成材料性质回归任务**中，原报告给出 baseline MSE = 2、candidate MSE = 5，并据此判断新方案更差。

独立试用发现：评价器先计算每批误差，再把批次等权平均；两批分别有 1 和 9 个有效样本，导致样本权重不一致。按任务要求改为所有有效样本等权后，同一份冻结预测得到 **3.6 和 1.8**，排序反转。

这个例子展示了 skill 如何把“结果不好”转成可检查的问题：先确认指标究竟算了什么，再讨论模型。任务材料、修复代码和前后版本试用记录见 [审查与试用](docs/skill-creator-review.md)。

## 深入使用

| 想了解的内容 | 入口 |
|---|---|
| Agent 的工作流程与按需资料 | [SKILL.md](SKILL.md) |
| 知识复用、表示与约束 | [科学模型设计](references/scientific-design.md) |
| 机制探针、消融与负结果 | [机制驱动实验](references/mechanism-experiments.md) |
| 训练运行正常却结论出错 | [静默故障排查](references/silent-failures.md) |
| 二维 `.npy` 特征内容检查脚本 | [特征检查工具](references/payload-integrity.md) |
| 训练记录、比较与恢复 | [运行产物](references/run-artifacts.md) |
| 安装、更新与回退 | [安装指南](docs/installation.md) |

## 贡献与交流

欢迎通过 [Issue](https://github.com/LZJ-Developer/model-training-skill/issues) 分享真实训练中遇到的问题，或提交提示词改进、跨领域案例和可复现的小检查。描述“什么任务、遇到什么现象、什么证据改变了判断”，有助于把个人经验沉淀成可复用的方法。

开发与本地验证见 [贡献指南](CONTRIBUTING.md)，行为评估与已执行记录见 [评估说明](evals/README.md)。GitHub Actions 保持关闭。

项目由 [LZJ-Developer](https://github.com/LZJ-Developer) 维护。设计参考 Hugging Face、ml-debug、K-Dense 与 Orchestra 的相关工作，来源及取舍见 [调研记录](docs/skill-research.md)；README 展示方式的比较见 [README 调研](docs/readme-design.md)。

## License

[MIT](LICENSE)。
