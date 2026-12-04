# 安装与更新

本仓库根目录就是 skill，安装后的目录名使用 `model-training`，其中保留 `SKILL.md`、`references/` 和 `scripts/`。安装是放置指令与资料；Python 库按实际训练项目需要管理。

## 选择安装位置

| 宿主 | 仅当前训练项目 | 当前用户的所有项目 |
|---|---|---|
| Codex | `<项目>/.agents/skills/model-training` | `~/.agents/skills/model-training` |
| Claude Code | `<项目>/.claude/skills/model-training` | `~/.claude/skills/model-training` |

任选一个作用域。路径与调用方式依据 [Codex 官方文档](https://learn.chatgpt.com/docs/build-skills) 和 [Claude Code 官方文档](https://code.claude.com/docs/en/skills)。

## 安装当前 AI4S 分支

在训练项目根目录执行，命令适用于 Bash 和 PowerShell：

```bash
git clone --branch codex/silent-training-contracts https://github.com/LZJ-Developer/model-training-skill.git .agents/skills/model-training
```

Claude Code 替换目标目录为 `.claude/skills/model-training`；用户级安装则使用表中的用户目录。当前 AI4S 改动在 [PR #3](https://github.com/LZJ-Developer/model-training-skill/pull/3)，合并后可改用默认分支。

也可下载所选分支的 ZIP，将解压目录改名为 `model-training`，放入对应位置。若希望将 skill 一起提交到训练项目，使用不含内层 `.git` 的 ZIP 文件快照，或明确作为 Git submodule 管理。

在助手的 skill 选择器中确认可见，Codex 使用 `$model-training`，Claude Code 使用 `/model-training`。尚未出现时检查目录层级，必要时重启会话。第一次可使用 [README 中的方案审查示例](../README.md#快速开始)。

## 更新与固定版本

Git 克隆安装可先检查本地修改，再拉取当前分支：

```bash
git -C .agents/skills/model-training status --short
git -C .agents/skills/model-training pull --ff-only
git -C .agents/skills/model-training rev-parse HEAD
```

有本地修改时先提交或另存。实验需要固定 skill 版本时，将最后一条命令的完整 SHA 写入运行记录，再使用 `git -C .agents/skills/model-training checkout --detach <完整SHA>` 切换到该版本。回退同样使用记录过的旧 SHA；更新 detached 安装时先 fetch，再选择新的提交。

ZIP 安装通过替换文件快照更新，保留原版本及本地修改即可回退。停用时将目录移出 skill 搜索路径。

## 辅助脚本与维护

二维 `.npy` 特征检查需要 NumPy，参数和示例见 [特征检查工具](../references/payload-integrity.md)。维护 skill 本身的开发依赖与检查命令见 [贡献指南](../CONTRIBUTING.md)。
