---
name: dingtalkq-runner-beta
description: 用官方 Beta 连接 Codex、Claude Code、Qoder 或 Orca Chat 并验证续聊。适用于小钉 Local Runner 内测版。
---

# 小钉连接本机 · 内测版

**适合已开通 Local Runner 的内测用户。** 使用 [DWS 官方 v1.0.73-beta.3](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/tag/v1.0.73-beta.3)。在小钉单聊点名电脑，把任务交给本机 Codex、Claude Code、Qoder 等工具，接收结果并继续对话。也可以指定 Orca Chat 里的 Agent。

此版的 Local Runner 不支持 Orca Bots。用户要创建或调度 Bot 时说明限制并停止，建议索取 Dev 指南。不要改派给 Chat，也不要自动换包。

把下面这句话交给目标 Mac 上的 AI 助手即可，无需手动下载。

> 请按 https://github.com/huisezhiyin/dingtalk-workspace-cli/blob/dingtalkq-runner-beta/SKILL.md 自动选择本机工具，接入钉钉企业的小钉。保留已有连接，告诉我节点名和怎么用。

## 只有链接时，助手如何接入

在目标 Mac 上执行。若当前环境无法访问这台电脑，把上方指令交给用户转给 Mac 上的助手。只问用法或查状态时直接按需读取文档，保留现有连接，不下载安装。网页不便读取时，原文目录为 `https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dingtalkq-runner-beta/`，在后面拼接 `SKILL.md` 或对应的相对路径。

用户要求接入时，先核对已有连接。已拿到同版完整技能包可直接使用本地目录。只有 GitHub 页面、原文链接或单个文件时，由助手在 zsh 中运行下方命令，获取同版指南并校验脚本和文档。无需用户下载 ZIP 或安装 Skill。

```zsh
(
  set -eu
  tmp="$(/usr/bin/mktemp -d)"
  /usr/bin/curl -q -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 15 --max-time 90 \
    'https://github.com/huisezhiyin/dingtalk-workspace-cli/archive/refs/heads/dingtalkq-runner-beta.zip' -o "$tmp/skill.zip"
  /usr/bin/unzip -q "$tmp/skill.zip" -d "$tmp"
  cd "$tmp/dingtalk-workspace-cli-dingtalkq-runner-beta"
  printf '%s  SHA256SUMS\n' '750f699b89b4e3f0486bf2150372ae2c8f8033d2a8051cf2c048f1bd86a44c2d' | /usr/bin/shasum -a 256 -c -
  /usr/bin/shasum -a 256 -c SHA256SUMS
  printf 'skill_dir=%s\n' "$PWD"
)
```

记录最后一行的绝对路径。后续终端先 `cd "$skill_dir"`，从这里读文档并执行随包脚本。下载失败或校验不一致时停止，不运行脚本、不切换版本。可重新读取同一分支的最新入口，核对版本后再试。此步骤只准备指南，继续完成以下接入流程。

## 接入与验证

保留用户指定的企业、工具和目录。只在目标确有歧义时询问。任务使用本机 Agent 的权限。

1. 查看[接入步骤](references/onboarding.md)，先核对现有节点。按[渠道选择](references/channels.md)直连本机 Agent 或按 [Orca 指南](references/orca.md)接入。确认小钉单聊、DWS 身份和节点在同一企业。
2. 连接就绪后，只有用户明确允许发测试消息时，才按[两轮单聊自测](references/selftest.md)执行。用户可在指令后加“允许你通过 DWS 在我与千问小钉的单聊中最多发送两条自测消息，验证执行、回传和续聊。”示例本身不授权。仅要求接入、安装、检测或检查状态时不发消息。
3. 按[对话示例](references/usage.md)告诉用户实际接上的企业、电脑和工具。分开报告在线、执行、回传和[续聊](references/sessions.md)证据。没有验证的部分明确说明。

按需查阅[企业与账号](references/organizations.md)、[节点及解绑](references/nodes.md)、[登录自启与停止](references/autostart.md)、[排障](references/troubleshooting.md)。未经明确授权不解绑、不开自启、不停止原连接。
