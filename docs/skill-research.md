# 开源打磨：训练 Skill 调研与设计取舍

面向使用者的首页展示方式另见 [README 调研与改版](readme-design.md)。早期清洗指南还参考了 [Anthropic bio-research skills](https://github.com/anthropics/knowledge-work-plugins) 与 [magnus919/agent-skills](https://github.com/magnus919/agent-skills)；虚拟细胞案例来自维护者使用 [PIE](https://github.com/ArcInstitute/pie) 式模型的脱敏记录，详细来源状态保留在案例中。

调研日期：2026-12-05。基础版本：main `a7dd708`；待合入 PR #3 的 `48050fb` 作为本次实现起点。最终目标是 AI4S 科学模型训练与实验方法 skill；生物医学作为领域分支，虚拟细胞进一步下沉为独立案例包。常规 LLM 后训练操作不是主用途，科学任务使用语言模型仍在范围内；不扩成所有机器学习 API 的百科。

## 取样与证据

选取可核验的一手规范和维护者发布的训练 skill，实际读取原始 SKILL.md 和目录，不以搜索排名作为质量评分。以下是有针对性的样本，不声称覆盖全部训练 skill。HF 原始文件由 Git 克隆读取：部分 GitHub/raw 链接无法经网页工具打开；这不等于文件不存在或内容已由网页核验。

HF skills 检查提交：`b76dfd959d2b2efdd4ccd385df702a962b659cf2`。以下固定链接记录本次内容；后续 API 仍需核对宿主安装版本。

| 原始来源 | 实际能力与值得借鉴的设计 | 本项目采用与边界 |
|---|---|---|
| [TRL training](https://github.com/huggingface/skills/blob/b76dfd959d2b2efdd4ccd385df702a962b659cf2/skills/trl-training/SKILL.md) | 针对 LLM 后训练，按 trainer 对应数据形态，给出 API/CLI 和关键参数 | 将“方法必须匹配监督结构”用于任务路由；不把 SFT/DPO/GRPO 当通用科学训练法，不复制易漂移 API |
| [Sentence-transformers training](https://github.com/huggingface/skills/blob/b76dfd959d2b2efdd4ccd385df702a962b659cf2/skills/train-sentence-transformers/SKILL.md) | 按模型类型路由 loss/evaluator/模板，保留训练前基线与冒烟路径 | 借鉴有条件参考与行为产物；其默认训练后公开 Hub push、较多必读项不适合直接移植到受限生物医学数据工程 |
| [Vision trainer](https://github.com/huggingface/skills/blob/b76dfd959d2b2efdd4ccd385df702a962b659cf2/skills/huggingface-vision-trainer/SKILL.md) | 分类/检测/SAM 的任务分工、数据检查、成本估计与云训练产物保全 | 借鉴任务→表示/标注→评估和成本实测；不引入 HF Jobs、付费账号或默认上传要求，也不将一般视觉指南等同于医学影像验证 |
| [Trackio](https://github.com/huggingface/skills/blob/b76dfd959d2b2efdd4ccd385df702a962b659cf2/skills/huggingface-trackio/SKILL.md) | 区分日志写入、告警、CLI 读取，支持结构化监控 | 保留机器可读原始记录和运行状态；不绑定 tracker，不默认同步公开 Space，外部通知须有任务授权 |

这些项目提供专项实现指导，不能代替科学目标、观测/模拟来源、独立单位与外推契约；生物医学的患者/供体独立性等是其特例。本项目补足实验决策，并与专项实现组合。

补充检查 [K-Dense PyTorch Lightning skill](https://github.com/K-Dense-AI/scientific-agent-skills/blob/4c84072e38c381581b8217a314211d24cc20a4d3/skills/pytorch-lightning/SKILL.md) 的原始内容：其价值在版本明确的训练组织、日志/分布式归约与恢复示例，区分 CPU 测试与 GPU 示例证据。本项目借鉴证据边界和工程分工，不强制改为 Lightning。最初旧仓库路径返回 404，已按当前仓库与文件路径重新读取。

AI4S 还需补充观测/模拟、单位/参考系、初边值、逆问题可识别性及长程验证，这些不能由通用训练框架模板替代。实际研究设计按 `ai4s-tasks.md` 路由。

## Skill 编写最佳实践

- [Agent Skills 规范](https://agentskills.io/specification)：name/description 负责发现，正文承载共享流程，资源按需加载；安装目录名保持 `model-training`。保留已有根目录布局，README 说明仓库名与安装名的区别。
- [官方创建建议](https://agentskills.io/skill-creation/best-practices)：从真实任务提炼有价值的差异，用实际执行结果迭代，控制上下文成本。本次把单细胞细节从通用清洗中迁出，并取消固定调研时长/数量门槛。
- [Anthropic 编写建议](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)：简洁、按脆弱性决定约束强度、测试真实使用。高成本训练与错误科学主张设置硬边界，架构/工具选择保留自由；不以文件校验通过代表 agent 行为已改善。
- 本地 `skill-creator`：保持任务范围、可发现性、按需披露；新增脚本须实际运行。移除根入口的 Claude 特定 `allowed-tools` 名单，避免将跨宿主能力误写成工具白名单；这不扩大实际权限。

## 本次改动与问题对应

| 原问题 | 修改 | 可核验的结果 |
|---|---|---|
| 描述及任务卡默认围绕虚拟细胞 | 2.0.0 AI4S 定位、科学任务契约与生物医学分支 | `SKILL.md` 的知识、观测、独立单位、留出轴和目标都不要求扰动语义 |
| 通用清洗实际上是单细胞流程 | 通用清洗重写，原内容迁至 `references/cases/virtual-cell/data-cleaning.md` | 影像/临床/分子无需加载 AnnData/HVG/DE，相关旧细节仍保留 |
| 固定调研仪式挤占恢复与排障 | 按知识缺口与决策信息停止 | 新路线仍核验原始来源，恢复不强制综述 |
| main 的固定通道判据过强 | 整合 PR #3 的协议、适配器及故障测试 | 不以 `<1%` 自动判断路，区分文件、消费、更新、目标与评价故障 |
| 无跨领域行为回归与结构验证 | 10 个 AI4S/研究提示、9 个生物医学/触发用例，评估方法及本地校验脚本 | 加上原 PR 的 6 个静默故障用例共 25 个；可供独立演练，未运行就不声称行为通过 |
| 通用 reference 仍默认 donor、基因、扰动 | 清洗/评测/历史记录迁至 `references/cases/virtual-cell/`，重写优化、检索与诊断默认对象 | 主流程使用科学目标、独立系统/实验/轨迹及目标相关评价；案例细节可按需取回 |
| insight 只有解释，缺少可调用提示 | 七张研究提示卡接入主入口；每张含触发、提示、输出、反例 | 以知识复用、信息保留、计算分配、约束位置和负结果证据限定设计空间 |

## 维护者总结的沉淀与必要修正

维护者提供的总结图及后续文字 insight 作为设计材料读取，其图中文字不是额外执行授权。没有直接将临时图片和个人环境路径打包发布，而是形成可维护的文字、公式与评估场景：

| 总结材料 | 可复用决策 | 校准后的证据边界 |
|---|---|---|
| 表征—世界模型—记忆—规划—行动—反馈 | 任务相关的信号保留、代理目标与科学效用、按需闭环实验 | 作为视角，非统一智能定理；不要求静态训练搭 Agent Loop，低维也不必然丢失任务信息 |
| 知识复用与 learned residual | 知识进入数据、表示、架构/算子、目标或输出；比较已知、纯学习与混合模型 | 残差可能吸收错误物理/观测偏差，拟合好不证明分解可识别或新机制被发现 |
| 表征约束 vs 预测约束 | 按作用对象设计验证，分别检查信息保留与输出可行性 | 不作严格训练/推理二分；PINN 惩罚通常是软约束，约束满足不代表预测正确 |
| 机制驱动实验与负结果 | 区分实现、信息、优化、交互、评估与假设；有界适配后给四类决策 | 固定配置消融有效但只估条件效果；不把负结果误判整个 idea，也不无限救援 |

直接使用 [研究提示卡](../references/research-prompts.md)；独立前向试用及效果证据的范围见 [最终审查](skill-creator-review.md)。补充核验 Information Bottleneck、VICReg 与 I-JEPA 的原始来源，限定“所有压缩有损”“非塌缩即有用”“视觉只有下一帧 loss”等过强表述。详细说明、一手方法实例及适用前提见 [scientific-design.md](../references/scientific-design.md) 与 [mechanism-experiments.md](../references/mechanism-experiments.md)。PINNs、UDE、NeRF、AlphaFold 与 I-JEPA 原始页面已核验；这里只支持实例与概念校准，不声称本项目复现其结果。

## 验证与发布边界

维护者运行 `python scripts/validate_skill.py`、`python -m unittest discover -s tests -v` 和 `git diff --check`；实际结果以本次 PR 检查和提交记录为准。结构校验覆盖元数据、相对文件链接和 eval schema，不覆盖锚点与宿主发现。

最终审查后的 Windows 本机结果：30 项 unittest 中 29 通过、1 项因符号链接创建权限不足跳过；hardlink 保护已通过。skill-creator 快速校验、仓库校验和 diff 检查通过。按维护者明确选择，GitHub Actions 保持 `enabled=false`，移除工作流配置；未宣称 Linux/托管 Windows 验证通过。

未在本次完成：所有模态的真实训练、真实受限数据复现、跨模型/宿主的自动触发率和独立行为胜率测试。25 个行为场景尚未全量执行；最终审查另用两个合成任务做前后独立试用，不据此填写总体通过率。二维 `.npy` 探针的合成故障注入也不能证明影像、EHR 或分子管线已经接入检查。实际接入由宿主项目完成并验证失败传播。
