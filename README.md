# AIY Hackathon Submission

专门用于 AIY Hackathon 2026 最终 GitHub 发布与提交检查的 Codex Skill。它会先只读审计，再在学生确认团队信息和仓库设置后协助修复、发布和核验。

> 非 AIY 组委会官方仓库。当前规则依据 2026-08-03 发布的 GitHub Builder Guide V2.0；如有更新，以组委会最新书面通知为准。

## 它会检查什么

- 仓库是否位于参赛学生个人账号下并设为 Public。
- 仓库名是否符合 `aiy202608-团队编号-队名`。
- `README.md`、MIT `LICENSE` 和 Topic 是否完整。
- 所有真实成员是否成为 Collaborator，并有可解释的真实贡献。
- 当前文件和 Git 历史是否包含密钥、密码、Token 或私有数据。
- 项目构建、测试、启动、Demo 和匿名访问是否经过真实验证。
- 最终仓库是否已交给组委会登记。

Skill 不会猜团队编号、成员、分工、赛道、截止时间或提交入口，也不会把未检查项目标成通过。

## 安装

### 方式一：下载 Release ZIP

下载 [最新版 `aiy-hackathon-submission.zip`](https://github.com/Eric8788/aiy-hackathon-submission/releases/latest/download/aiy-hackathon-submission.zip)，解压到 Codex Skills 目录。

macOS / Linux：

```bash
mkdir -p ~/.codex/skills
unzip aiy-hackathon-submission.zip -d ~/.codex/skills/
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME\.codex\skills"
Expand-Archive .\aiy-hackathon-submission.zip "$HOME\.codex\skills" -Force
```

### 方式二：从源码安装

```bash
git clone https://github.com/Eric8788/aiy-hackathon-submission.git
mkdir -p ~/.codex/skills
cp -R aiy-hackathon-submission/aiy-hackathon-submission ~/.codex/skills/
```

安装后重新打开一个 Codex 任务。

## 启动 Prompt

在参赛项目根目录向 Codex 发送：

```markdown
请使用 $aiy-hackathon-submission，并配合 $aiy-hackathon-coach。

先读取项目根目录的 AGENTS.md、README.md、TASKS.md 和
docs/competition-state.md。先只读审计，不要修改文件、仓库设置或发布。

请给出：
1. 六条官方 GitHub 硬性要求各自的状态和证据；
2. 仍需学生或组委会确认的信息；
3. 构建、测试、Demo、隐私和贡献记录中的风险；
4. 下一项最小交付物及验收条件。

团队编号、队名、仓库托管人、成员、分工和赛道未经确认不得猜测。
需要登录 GitHub 时使用 OAuth、gh auth login 或设备授权，不要索要 Token。
```

`$aiy-hackathon-coach` 用于完整备赛和路演阶段；本 Skill 专门负责最终 GitHub 提交门禁。没有安装 Coach 时，也可以单独运行本 Skill。

## 本地校验脚本

Skill 内含只读检查脚本：

```bash
python3 ~/.codex/skills/aiy-hackathon-submission/scripts/validate_submission.py \
  /path/to/project \
  --expected-repo-name aiy202608-hd0001-team-name \
  --license-name "Real Contributor One"
```

它会检查仓库命名、README 占位符、MIT License、`.env`、当前文件和 Git 历史中的常见密钥风险。在线可见性、Collaborator、Topic、真实分工和私有数据仍必须由 Codex 与学生结合 GitHub 和项目内容核验。

## 安全原则

- 不把 GitHub Token、API Key 或密码粘贴进聊天、代码、文档和截图。
- 如果密钥曾进入 Git 历史，先撤销或轮换，再经确认清理历史。
- 删除当前文件并不等于删除历史泄露。
- 不伪造 Commit、测试结果、在线地址、用户数据或完成状态。

## 仓库结构

```text
aiy-hackathon-submission/  Codex Skill 源码
dist/                      可直接分发的 ZIP
```

## 许可

本仓库采用 [MIT License](./LICENSE)。
