**适合开发和调试 Orca Bots 的共创用户。** 使用 [DWS 开发预览包 @VERSION@](https://github.com/huisezhiyin/dingtalk-workspace-cli/releases/tag/orca-preview-20261215-@VERSION@)，由个人 Fork 构建，未经 Apple 公证。支持直连本机工具、Orca Chat，以及单节点发现、按名调度多个本机 Bot。主 Bot 默认复用 Home 会话，可提议创建新 Bot，需在 Orca 桌面确认。此包不包含 Bot 自主任务主动推送。

把下面这句话交给目标 Mac 上的 AI 助手即可，无需手动下载。

> 请按 https://github.com/huisezhiyin/dingtalk-workspace-cli/blob/@NAME@/SKILL.md 通过本机 Orca 主 Bot 接入钉钉企业的小钉。保留已有连接，告诉我怎么调试 Bot。

只想使用 Codex 等本机 CLI 时直接连接，不需要 Orca。要求普通 Orca Chat 时明确选择 Agent，设置 `orca_id`。使用主 Bot 时按 [Orca 指南](references/orca.md)选定本机未暂停的 Bot，将实际 ID 设为 `orca_bot`，即使只有一个也要记录，便于同一节点自测。两个变量仅设置对应的一个。
