---
name: dingtalkq-runner-dev
description: 用开发预览包连接本机工具和 Orca Chat，发现并调度本机 Orca Bots。适用于小钉 Local Runner 开发版。
---

# 小钉连接本机 · 开发版

**适合开发和调试 Orca Bots 的共创用户。** 使用 [DWS 开发预览包 95868df](https://github.com/huisezhiyin/dingtalk-workspace-cli/releases/tag/orca-preview-20261215-95868df)，由个人 Fork 构建，未经 Apple 公证。支持直连本机工具、Orca Chat，以及单节点发现、按名调度多个本机 Bot。主 Bot 默认复用 Home 会话，可提议创建新 Bot，需在 Orca 桌面确认。此包不包含 Bot 自主任务主动推送。

把下面这句话交给目标 Mac 上的 AI 助手即可，无需手动下载。

> 请按 https://github.com/huisezhiyin/dingtalk-workspace-cli/blob/dingtalkq-runner-dev/SKILL.md 通过本机 Orca 主 Bot 接入钉钉企业的小钉。保留已有连接，告诉我怎么调试 Bot。

只想使用 Codex 等本机 CLI 时直接连接，不需要 Orca。要求普通 Orca Chat 时明确选择 Agent，设置 `orca_id`。使用主 Bot 时按 [Orca 指南](references/orca.md)选定本机未暂停的 Bot，将实际 ID 设为 `orca_bot`，即使只有一个也要记录，便于同一节点自测。两个变量仅设置对应的一个。

## 只有链接时，助手如何接入

在目标 Mac 上执行。若当前环境无法访问这台电脑，把上方指令交给用户转给 Mac 上的助手。只问用法或查状态时直接按需读取文档，保留现有连接，不下载安装。网页不便读取时，原文目录为 `https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dingtalkq-runner-dev/`，在后面拼接 `SKILL.md` 或对应的相对路径。

用户要求接入时，先核对已有连接。已拿到同版完整技能包可直接使用本地目录。只有 GitHub 页面、原文链接或单个文件时，由助手在 zsh 中运行下方命令，获取同版指南并校验脚本和文档。无需用户下载 ZIP 或安装 Skill。

```zsh
(
  set -eu
  tmp="$(/usr/bin/mktemp -d)"
  /usr/bin/curl -q -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 15 --max-time 90 \
    'https://github.com/huisezhiyin/dingtalk-workspace-cli/archive/refs/heads/dingtalkq-runner-dev.zip' -o "$tmp/skill.zip"
  /usr/bin/unzip -q "$tmp/skill.zip" -d "$tmp"
  cd "$tmp/dingtalk-workspace-cli-dingtalkq-runner-dev"
  printf '%s  SHA256SUMS\n' 'dcbf9a95ccb29b380cbd27dc178ff55f975f9c14f3c67ede6f9669e4b4dcc09b' | /usr/bin/shasum -a 256 -c -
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
