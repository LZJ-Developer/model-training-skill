# Git 与开源协作约定

共享规则放进仓库，本地操作偏好保存在各克隆的 `.git/config`，托管权限由 GitHub 管理；三者不会自动同步。

## 仓库内的共享规则

- `.gitattributes` 将文本规范为 LF，并声明二进制文件；`.bat/.cmd` 使用 CRLF。它随克隆传播，比依赖每位贡献者的全局 `autocrlf` 更明确。已有文件规范化后用 `git diff --check` 和差异审查确认内容。
- `.editorconfig` 统一 UTF-8、换行和缩进；Markdown 保留有意使用的行末空格。
- `.gitignore` 忽略 Python 缓存、虚拟环境、凭据文件及根目录的本地产物。没有忽略全部 `.npy` 等科学数据后缀，小型公开测试夹具仍可显式提交；忽略规则不能清除已经跟踪的敏感内容。
- 贡献指南、issue 表单和 PR 模板要求说明问题、适用范围与证据状态；MIT 许可沿用原仓库。

规则依据：[Git attributes](https://git-scm.com/docs/gitattributes)、[Git ignore](https://git-scm.com/docs/gitignore)、[GitHub 社区文件](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file)。

## 当前克隆的本地设置

本次维护对当前克隆采用以下设置，不修改全局 Git 身份或其他仓库；贡献者可按自身工作流选择：

```bash
git config --local core.autocrlf false
git config --local core.eol lf
git config --local pull.ff only
git config --local fetch.prune true
git config --local push.default simple
```

`pull.ff=only` 在本地与远端分叉时停下，让维护者选择合并或变基；它不自动改写提交。`fetch.prune` 清理已删除的远端跟踪引用，不删除本地分支。`push.default=simple` 可阻止分支名不匹配的隐式推送，明确目的分支时用 `git push origin HEAD:<目标分支>`。参见 [Git config](https://git-scm.com/docs/git-config)。

## 本地验证与 GitHub 设置

按维护者选择，GitHub Actions 保持关闭，仓库不附带自动工作流或依赖更新机器人配置。贡献者按 [贡献指南](../CONTRIBUTING.md) 在本地验证并在 PR 中记录实际命令、结果与跳过原因。没有 CI run 就不标为 CI 通过；本机测试不代表其他平台已验证，也不代表 agent 行为或科学效果。

不把贡献者自己的分支治理偏好写成强制全局配置。合并策略与默认分支保护需结合维护人数和发布流程决定；本次不新增必需审阅者或自动合并权限。
