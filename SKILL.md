---
name: dingtalkq-runner-beta
description: 用官方 Beta 连接 Codex、Claude Code、Qoder 或 Orca Chat 并验证续聊。适用于小钉 Local Runner 内测版。
---

# 小钉连接本机 · 内测版

**适合已开通 Local Runner 的内测用户。** 使用 [DWS 官方 v1.0.73-beta.3](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/tag/v1.0.73-beta.3)。在小钉单聊点名电脑，把任务交给本机 Codex、Claude Code、Qoder 等工具，接收结果并继续对话。也可以指定 Orca Chat 里的 Agent。

此版的 Local Runner 不支持 Orca Bots。用户要创建或调度 Bot 时说明限制并停止，建议索取 Dev 指南。不要改派给 Chat，也不要自动换包。

> 请用 $dingtalkq-runner-beta 自动选择本机工具，把办公 Mac 接入钉钉企业的小钉。允许在我与千问小钉的单聊中发送最多两条自测消息，验证执行、回传和续聊。

## 接入与验证

仅解释用法时直接回答。操作应在目标 Mac 上执行。当前环境无法访问目标电脑时，让用户把这份完整技能包和需求交给目标 Mac 上的助手。保留用户指定的企业、工具和目录。只在目标确有歧义时询问。

1. 查看[接入步骤](references/onboarding.md)，先核对现有节点。按[渠道选择](references/channels.md)直连本机 Agent 或按 [Orca 指南](references/orca.md)接入。确认小钉单聊、DWS 身份和节点在同一企业。
2. 连接就绪后，只有用户明确允许发测试消息时，才按[两轮单聊自测](references/selftest.md)执行。上面的示例不授予任何权限。仅要求安装、检测或检查状态时不发消息。
3. 按[对话示例](references/usage.md)告诉用户实际接上的企业、电脑和工具。分开报告在线、执行、回传和[续聊](references/sessions.md)证据。没有验证的部分明确说明。

按需查阅[企业与账号](references/organizations.md)、[节点及解绑](references/nodes.md)、[登录自启与停止](references/autostart.md)、[排障](references/troubleshooting.md)。未经明确授权不解绑、不开自启、不停止原连接。
