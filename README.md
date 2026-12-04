# model-training

面向 **科学问题的模型训练 skill（AI4S，AI for Science）**，覆盖物理模拟与动力学、化学材料、生物医学及科学多模态中的任务定义、模型设计、训练、排障、评估与复现。

核心问题是：哪些科学知识应交给表示、数据、约束或确定性程序，模型还需要学习什么，什么实验能区分“idea 无效”和“实现/信息/优化/评估失败”。训练损失只是代理，最终要用科学目标、外推条件和实际成本判断。仓库保留 `model-training` 名称以兼容已有调用。

本项目的重点区别于常规 LLM 预训练/SFT/DPO/GRPO 操作指南：它处理科学数据与模拟来源、量纲/坐标/初边值、先验/约束、可识别性、长程动力学和机制证据。科学任务可以使用语言模型，但不能以 token loss 或通用文本分数代替领域验证。

生物医学是按需领域分支，虚拟细胞的特化流程完整保留为 [案例包](references/cases/virtual-cell/README.md)。**指导范围不等于所有领域均已完成训练验证**；本仓库当前可执行适配器仅覆盖二维 `.npy` 特征内容检查。

维护者的 insight 整理为七张 [研究提示卡](references/research-prompts.md)：先决定搜索空间、保留目标信息、分配计算、选择约束位置、检查代理目标，以及避免负结果与消融误归因。每张卡包含触发场景、可直接调用的提示、输出要求与反例。

这是中文工作流与辅助脚本包，安装本身不安装 Python 库、不启动训练，也不修改全局环境。有效载荷探针需要项目环境已有 NumPy；实际执行仍受宿主工具、数据权限和任务预算约束。

## 内容与按需读取

仓库根目录就是 skill 目录，`SKILL.md` 与 `references/` 必须一起保留。

```text
model-training/                 # 安装后的目录名
├── SKILL.md                    # 范围、核心流程与路由
├── scripts/
│   ├── validate_skill.py       # 元数据、相对引用与评估结构检查
│   └── audit_embedding_payload.py # 二维 .npy 内容探针与非零退出门禁
├── tests/
│   ├── test_validate_skill.py   # 损坏元数据、引用和评估结构的拒绝测试
│   └── test_audit_embedding_payload.py # 合成故障注入与启动阻断验证
├── evals/
│   ├── README.md              # 行为评估方法与证据边界
│   ├── ai4s-training.json      # 科学设计、机制负结果与LLM边界
│   ├── biomedical-training.json # 跨模态、恢复与误触发用例
│   └── silent-failures.json    # 跨层行为场景与独立评审标准
└── references/
    ├── literature-search.md    # 训练前文献 + GitHub 调研协议
    ├── ai4s-tasks.md           # 科学任务、观测/模拟、独立性与外推
    ├── research-prompts.md     # 七张研究提示卡：从 insight 到区分实验
    ├── scientific-design.md    # 知识、表征、约束、学习残差与反馈
    ├── mechanism-experiments.md # 机制探针、交互、负结果与停止决策
    ├── biomedical-tasks.md     # 生物医学分支：表示、切分、指标与基线
    ├── data-cleaning.md        # 通用表示、QC、切分与泄漏
    ├── silent-failures.md      # 主张→前提→可证伪检查→执行动作的跨层协议
    ├── payload-integrity.md    # 有效载荷、真实消费、启动门禁与事故处置
    ├── diagnostics.md          # 数值、梯度、指标与复现排障
    ├── recipes.md              # 有条件的超参、容量与预算建议
    ├── run-artifacts.md        # 任务卡、溯源、比较与恢复记录
    ├── htca-bboc.md            # 可选研究视角及其边界
    └── cases/
        ├── README.md              # 经验迁移、来源与适用边界
        ├── scientific-examples.md # 动力学/材料设计示例，未运行实验
        └── virtual-cell/
            ├── README.md          # 完整脱敏案例
            ├── data-cleaning.md   # 单细胞清洗、HVG、pseudobulk、DE
            └── evaluation.md      # 未见背景/扰动/双未见与评价协议
```

入口只提供共享约束；清洗、排障或实验报告时再读取对应 reference。脱敏案例用于说明推理过程，其中维护者报告的结果与可公开核验的证据分别标注，不能将案例数值视为新任务的性能保证。

## 静默故障防护

流程正常不代表承载结论的关系正确。新增 [references/silent-failures.md](references/silent-failures.md) 从主张反推关键前提，要求有区分力的独立观测、健康/故障对照、执行边界上的失败动作及可追踪身份，覆盖内容、映射/缓存、训练更新、损失、checkpoint/评测和汇总；按当前风险选检查，不机械重跑大全。

只读 mmap 探针是一个已实现的**文件适配器**：分层或全量分块检查二维 `.npy` 的零行、非有限值、范数及显式方差判据，输出范围明确的 JSON，违约返回非零。它不代表通用协议已自动接入任意训练器；宿主须传播失败并核对真实消费路径，详见 [references/payload-integrity.md](references/payload-integrity.md)。

合成故障注入可在已有 NumPy 的项目环境中运行 `python -m unittest discover -s tests -v`。这些测试验证检测器与假训练启动关系，不是实际生物数据、真实下载根因或模型收益的验证。

维护 skill 时可按 [evals/silent-failures.json](evals/silent-failures.json) 做独立行为评估：只把原始任务给执行者，再由评审者看标准与实际轨迹；覆盖索引、optimizer、有效权重、evaluator、汇总与合法缺失。它不是自动测试通过报告，普通训练不必加载这些评估材料。

## 使用示例

安装后可向 agent 提出以下请求；这些是触发示例，不是已运行的实验结果：

- “用 `$model-training` 的研究提示卡先限定搜索空间：哪些知识可直接编码，模型还需学习什么，哪些先验可能误删真正的解？”
- “用研究提示卡比较表示约束与输出约束；检查任务信息保留、约束可行性与先验失效区。”

- “用 `$model-training` 设计 PDE 代理实验，检查量纲、初边值、轨迹留出和长程稳定性，预算内先跑可解小例。”
- “用 `$model-training` 分析守恒分支的负结果，区分机制、表征、优化与交互，不直接加算力或判 idea 无效。”
- “用 `$model-training` 比较已知动力学、纯数据与混合残差模型，核验参数可识别性及新参数区间外推。”
- “用 `$model-training` 审计病理分类实验：同患者的 patch 可能跨训练验证集，目标是新患者和新中心。”
- “用 `$model-training` 训练 ECG 事件预测模型，先核验时间窗、患者划分和基线；预算是一张现有 GPU 两小时。”
- “用 `$model-training` 检查分子多任务预测的缺失标签、SMILES 重复和新骨架泛化。”
- “用 `$model-training` 恢复现有训练，只续跑剩余预算，保留原框架和有效调研。”

新问题按决策缺口补足文献/代码调研，必要时扩展相邻领域；已有窄修复和恢复不强制重做综述。研究卡明确最接近工作、可比基线、评测与尚未核验项，见 [调研协议](references/literature-search.md)。常规 LLM 后训练操作、仅论文解释、一般统计分析或个体临床决策不应触发本流程。

## 维护与验证

开发依赖位于 [requirements-dev.txt](requirements-dev.txt)，安装到隔离环境即可；skill 安装本身不会安装这些依赖。

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate_skill.py
python -m unittest discover -s tests -v
git diff --check
```

GitHub Actions 按维护者选择保持关闭；维护时在本地运行上述检查，并记录平台、结果和跳过原因。符号链接不可创建时相关保护测试显式跳过。结构检查排除本地虚拟环境、缓存和根目录的生成产物，不验证 Markdown 锚点、宿主自动发现或 agent 决策质量。跨模态行为评估按 [evals/README.md](evals/README.md) 执行并留轨迹，不能以 JSON 可解析替代行为通过。贡献流程见 [CONTRIBUTING.md](CONTRIBUTING.md)，换行/忽略规则及仓库级配置见 [Git 协作约定](docs/git-workflow.md)。设计调研见 [开源打磨调研](docs/skill-research.md)，最终审查与试用边界见 [skill-creator 审查](docs/skill-creator-review.md)。

## 安装

以下是手动安装说明，默认不执行。安装者应先审阅拟使用的提交。**每个宿主选择一个作用域**，避免项目级和用户级同时安装同名 skill。

| 宿主与作用域 | 目标目录 |
|---|---|
| Codex 项目级（优先用于具体训练项目） | `<训练项目>/.agents/skills/model-training` |
| Codex 用户级（可选，跨项目） | `~/.agents/skills/model-training` |
| Claude Code 项目级 | `<训练项目>/.claude/skills/model-training` |
| Claude Code 用户级（可选） | `~/.claude/skills/model-training` |

上述 Codex 路径来自[官方本地 skill 文档](https://learn.chatgpt.com/docs/build-skills)，Claude Code 路径来自[官方 skills 文档](https://code.claude.com/docs/en/skills)。历史版本或部分工具使用 `~/.codex/skills`，应按实际宿主版本核验，不应在两个用户目录重复安装。

### Windows PowerShell：Codex 项目级

从**训练项目根目录**运行。先把 `REVIEWED_COMMIT_SHA` 替换为已经审阅的完整提交 SHA；`--no-checkout` 避免先把浮动分支内容装成可发现的 skill。

```powershell
$skillTarget = '.agents/skills/model-training'
$skillCommit = 'REVIEWED_COMMIT_SHA'
if ($skillCommit -notmatch '^[0-9a-fA-F]{40}$') { throw '先填写已审阅的完整提交 SHA' }
if (Test-Path -LiteralPath $skillTarget) { throw '目标已存在，先检查已有安装' }
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $skillTarget) | Out-Null
git clone --no-checkout https://github.com/LZJ-Developer/model-training-skill.git $skillTarget
if ($LASTEXITCODE -ne 0) { throw '克隆失败，停止安装' }
git -C $skillTarget checkout --detach $skillCommit
if ($LASTEXITCODE -ne 0) { throw '指定版本载入失败，停止安装' }
git -C $skillTarget rev-parse HEAD
$skillEntry = Join-Path $skillTarget 'SKILL.md'
if (-not (Test-Path -LiteralPath $skillEntry -PathType Leaf)) { throw '缺少 SKILL.md' }
$skillLinks = [regex]::Matches((Get-Content -LiteralPath $skillEntry -Raw -Encoding UTF8), '\]\((references/[^)#]+)(?:#[^)]*)?\)')
foreach ($skillLink in $skillLinks) {
    $referencePath = Join-Path $skillTarget $skillLink.Groups[1].Value
    if (-not (Test-Path -LiteralPath $referencePath -PathType Leaf)) { throw "缺少引用：$referencePath" }
}
```

目标目录已存在时，应停下检查已有安装，不覆盖或另叠一层目录。用户级可将 `$skillTarget` 改为 `Join-Path $HOME '.agents/skills/model-training'`；Claude Code 则将 `.agents/skills` 换为 `.claude/skills`。这些设置是替代选项，无需逐一执行。

### 已有本地克隆

应复制**包含根 `SKILL.md` 的完整目录**到所选目标，而非寻找仓库中不存在的 `model-training/` 子目录。例如源目录可名为 `model-training-skill`，复制后的目标目录名为 `model-training`。先确认源提交和本地差异；含 `.git` 的副本若需提交进训练项目，应明确选择普通文件快照、submodule 等版本管理方式，避免无意嵌套 Git 仓库。

### 验证发现与调用

先确认目标目录中存在 `SKILL.md` 与所有相对引用。在宿主的 skill 列表/选择器中确认 `model-training` 可见；Codex 可显式使用 `$model-training`，Claude Code 可使用 `/model-training`。若未出现，按对应宿主文档检查作用域、版本与配置，必要时重启会话。[Codex 调用与发现](https://learn.chatgpt.com/docs/build-skills)、[Claude Code 调用与发现](https://code.claude.com/docs/en/skills)。

首次可只要求审查一张任务卡，确认其选择了相关 reference，并且没有自动安装依赖或启动训练。安装成功只证明指令被发现，不证明训练环境可用或科学判断正确。

### 更新与回退

记录安装路径、完整提交 SHA，以及保留的本地修改。更新前先检查 `git status`，保留旧 SHA 和本地修改，再获取候选提交，比较 `SKILL.md` 与 `references/` 的差异；审阅通过后才切换到新的固定 SHA，并重新验证发现与一个真实用例。不要对脏工作区强制 checkout、reset 或覆盖复制。

回退时，在确认没有待保留修改后切回旧 SHA；若使用文件快照，则从放在 skill 搜索目录之外的备份恢复。停用时可将该目录移到搜索路径之外，保留文件以便恢复；不需要修改全局环境或删除训练数据。

## 维护者的设计视角

维护者总结图和文字 insight 已整理为可直接调用的 [研究提示卡](references/research-prompts.md)，概念依据与实验协议见 [科学模型设计](references/scientific-design.md) 和 [机制驱动实验](references/mechanism-experiments.md)：任务相关的信号/噪声、知识复用、学习残差、表征/输出约束、优化与交互、证据闭环和四类停止决策。这些材料是可检验的研究工具；“统一智能”表达式不作为定理，负结果也不自动触发无限救援。原图未直接打包，避免把观点图片替代可维护的指令与证据。

## 来源与维护

流程设计参考 [wassname/ml-debug](https://github.com/wassname/ml-debug)、[K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) 与 [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs)；清洗部分还参考 [Anthropic bio-research skills](https://github.com/anthropics/knowledge-work-plugins) 与 [magnus919/agent-skills](https://github.com/magnus919/agent-skills)。这些链接用于追溯思路，不代表其当前 API、默认值或规则适用于所有任务。

扰动案例来自维护者使用 [PIE](https://github.com/ArcInstitute/pie) 式模型的脱敏工作记录。上游仓库不能替代本地实验的证据；引用与复用需保留案例中的适用条件、来源状态和未决项。后续修改应由真实使用中的失败或行为验证驱动，优先收窄不成立的规则。

## License

MIT，见 [LICENSE](LICENSE)。上游项目采用各自许可证；本仓库未附带其运行时代码。
