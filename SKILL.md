---
name: dingtalkq-runner-dev
description: 用开发预览包连接本机工具和 Orca Chat，发现并调度本机 Orca Bots。适用于小钉 Local Runner 开发版。
---

# 小钉连接本机 · 开发版

**适合开发和调试 Orca Bots 的共创用户。** 使用 [DWS 开发预览包 95868df](https://github.com/huisezhiyin/dingtalk-workspace-cli/releases/tag/orca-preview-20261215-95868df)，由个人 Fork 构建，未经 Apple 公证。支持直连本机工具、Orca Chat，以及单节点发现、按名调度多个本机 Bot。主 Bot 默认复用 Home 会话，可提议创建新 Bot，需在 Orca 桌面确认。此包不包含 Bot 自主任务主动推送。

> 请用 $dingtalkq-runner-dev 通过本机 Orca 主 Bot 接入钉钉企业的小钉。允许在我与千问小钉的单聊中发送最多两条自测消息，验证执行、回传和续聊。

只想使用 Codex 等本机 CLI 时直接连接，不需要 Orca。要求普通 Orca Chat 时明确选择 Agent，设置 `orca_id`。使用主 Bot 时按 [Orca 指南](references/orca.md)选定本机未暂停的 Bot，将实际 ID 设为 `orca_bot`，即使只有一个也要记录，便于同一节点自测。两个变量仅设置对应的一个。

## 接入与验证

仅解释用法时直接回答。操作应在目标 Mac 上执行。当前环境无法访问目标电脑时，让用户把这份完整技能包和需求交给目标 Mac 上的助手。保留用户指定的企业、工具和目录。只在目标确有歧义时询问。

1. 查看[接入步骤](references/onboarding.md)，先核对现有节点。按[渠道选择](references/channels.md)直连本机 Agent 或按 [Orca 指南](references/orca.md)接入。确认小钉单聊、DWS 身份和节点在同一企业。
2. 连接就绪后，只有用户明确允许发测试消息时，才按[两轮单聊自测](references/selftest.md)执行。上面的示例不授予任何权限。仅要求安装、检测或检查状态时不发消息。
3. 按[对话示例](references/usage.md)告诉用户实际接上的企业、电脑和工具。分开报告在线、执行、回传和[续聊](references/sessions.md)证据。没有验证的部分明确说明。

按需查阅[企业与账号](references/organizations.md)、[节点及解绑](references/nodes.md)、[登录自启与停止](references/autostart.md)、[排障](references/troubleshooting.md)。未经明确授权不解绑、不开自启、不停止原连接。
