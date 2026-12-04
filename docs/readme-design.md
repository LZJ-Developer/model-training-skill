# README 展示方式调研

调研日期：2026-12-05。目标是让第一次访问仓库的研究者看懂用途、找到相关场景并完成首次使用。以下比较来自实际读取的一手 README，固定到本次检查的提交；它们是表达方式样本，并非技能效果排名。

## 借鉴了什么

| 样本 | 读者看到的组织方式 | 本项目采用 |
|---|---|---|
| [Hugging Face Skills](https://github.com/huggingface/skills/blob/b76dfd959d2b2efdd4ccd385df702a962b659cf2/README.md) | 简短说明用途，提供安装入口、能力表与可复制的调用句 | 首屏说明价值，快速开始前移，给出完整首次请求 |
| [Orchestra AI Research Skills](https://github.com/Orchestra-Research/AI-Research-SKILLs/blob/773a52944ba4747a18bd4ae9ade53fff041adcbc/README.md) | 快速安装、分类表、演示和按读者角色组织的用途 | 用问题与产物表帮助选择入口，保留少量高价值示例 |
| [ml-debug](https://github.com/wassname/ml-debug/blob/d09aa49083592d29c363a5324554b3f463d1490b/README.md) | 用问题场景选择 skill；明确 README 供人阅读，SKILL.md 承载指令；保留作者的研究经验 | 研究观点用自然语言讲清，执行细则交给 skill 和专项 reference |
| [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills/blob/4c84072e38c381581b8217a314211d24cc20a4d3/README.md) | 用途介绍、快速上手，以及“目标—提示词—调用技能”的实例 | 场景之后紧跟可复制请求和预期交付 |

[GitHub 官方 README 建议](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) 将项目用途、价值、上手方式、求助与维护者列为主要信息。以上样本提供了具体表达方式；本项目据此作编辑选择，没有沿用上游的规模、性能或效果宣传。

## 本次调整

- 阅读顺序改为：一句定位 → 问题与产物 → 安装和首次调用 → 核心研究思路 → 场景示例 → 实际试用 → 深入资料与贡献。
- 用研究者面对的问题组织导航，替换首页完整目录树和逐文件解释。
- 将安装作用域、固定 SHA、更新、回退等进阶操作移到 [安装指南](installation.md)。首页使用可直接执行的现有分支安装命令；PR 合并后再切换默认分支说明。
- 保留知识复用、任务相关信息、约束位置和负结果归因四个识别度最高的观点，七张提示卡作为进一步使用入口。
- 用已有的合成评价器排障试用展示工作方式。标题和正文保留合成任务语境，完整方法与局限链接到 [试用记录](skill-creator-review.md)。
- 单元测试、校验器范围、跳过原因和跨平台情况继续由贡献与评估文档维护，避免在每段功能介绍后重复解释。

## 检查方式

本轮只修改面向人的文档及相关安装表述，skill 指令、脚本和行为试用记录未变。检查相对文件链接、首页锚点、Markdown 代码块与表格解析，以及安装命令指向的实际分支；没有把这轮编辑视为 agent 能力评测。
