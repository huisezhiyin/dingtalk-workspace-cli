---
name: dingtalkq-runner-release
description: 用官方稳定版连接本机 Codex、Claude Code、Qoder 等工具，或通过 Orca 使用 Chat 与原生 Orca Bots（面向钉钉组织全员）。适用于小钉 Local Runner 钉钉内部正式版。
---

# 小钉连接本机 · 钉钉内部正式版

**面向钉钉内部全员（企业AI事业部）的正式接入指南。** 使用 [DWS 官方稳定版 v1.0.73](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/tag/v1.0.73)（Apple 官方签名包，独立目录安装，不修改系统 `dws`）。钉钉组织双端灰度已全员开通，无需单独申请白名单，也无需升级小钉模板。

支持两类本机能力：
- **直连本机 Agent**：Codex、Claude Code、Qoder、QoderWork、CodeBuddy、WorkBuddy、Pi（无需安装 Orca）。
- **Orca Chat 与原生 Orca Bots**：普通 Orca Chat（如 Codex、OpenCode 2），以及单节点发现多 Bot、按名派单、默认主 Bot Home 连续对话和在小钉单聊提议新建 Bot（需在 Orca 桌面点卡确认）。

> 边界提示：当前版本为“小钉派单 → 本机执行 → 回传结果”，暂不含 Bot 自主/定时任务完成后的主动推送。阿里巴巴组织请等待 `dws-ali` 同步后的阿里专版 Skill，不要混用本指南。

把下方任一句交给目标 Mac 上的 AI 助手即可，无需手动下载。

- **推荐给 Orca 用户（接入本机 Orca 主 Bot，开箱调度/调试 Bots）**：

> 请按 https://github.com/huisezhiyin/dingtalk-workspace-cli/blob/dingtalkq-runner-release/SKILL.md 通过本机 Orca 主 Bot 接入钉钉企业的小钉。保留已有连接，告诉我节点名以及怎么在小钉里调度和新建 Bot。

- **通用接入（自动选择本机 Codex / Claude Code / Qoder 或 Orca）**：

> 请按 https://github.com/huisezhiyin/dingtalk-workspace-cli/blob/dingtalkq-runner-release/SKILL.md 自动选择本机工具，接入钉钉企业的小钉。保留已有连接，告诉我节点名和怎么用。

一键脚本适用于 macOS（Apple 芯片或 Intel Mac）与 `jq`。Windows / Linux 用户可直接从 [官方 v1.0.73 Release](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/tag/v1.0.73) 安装 `dws` 后按命令行接入：`dws --profile <corpId:userId> dev runner connect --channel <渠道> --agent-workdir <目录>`（裸 `--channel orca` 为普通 Orca Chat，显式加 `--orca-bot <主Bot名或ID>` 为 Orca 主 Bot 模式）。

## 只有链接时，助手如何接入

在目标 Mac 上执行。若当前环境无法访问这台电脑，把上方指令交给用户转给 Mac 上的助手。只问用法或查状态时直接按需读取文档，保留现有连接，不下载安装。网页不便读取时，原文目录为 `https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dingtalkq-runner-release/`，在后面拼接 `SKILL.md` 或对应的相对路径。

用户要求接入时，先核对已有连接。已拿到同版完整技能包可直接使用本地目录。只有 GitHub 页面、原文链接或单个文件时，由助手在 zsh 中运行下方命令，获取同版指南并校验脚本和文档。无需用户下载 ZIP 或安装 Skill。

```zsh
(
  set -eu
  tmp="$(/usr/bin/mktemp -d)"
  /usr/bin/curl -q -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 15 --max-time 90 \
    'https://github.com/huisezhiyin/dingtalk-workspace-cli/archive/refs/heads/dingtalkq-runner-release.zip' -o "$tmp/skill.zip"
  /usr/bin/unzip -q "$tmp/skill.zip" -d "$tmp"
  cd "$tmp/dingtalk-workspace-cli-dingtalkq-runner-release"
  printf '%s  SHA256SUMS\n' 'd45d0aee82913aa6de6f96046a3db1526b2d309d2f16ff546d8c7a8472f7953a' | /usr/bin/shasum -a 256 -c -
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
