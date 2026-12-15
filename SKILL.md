---
name: dingtalkq-runner
description: 查询官方稳定版能否接入小钉 Local Runner，说明开通条件和当前限制。适用于小钉 Local Runner 正式版。
---

# 小钉连接本机 · 正式版

**当前正式版暂不提供 Local Runner 接入。** [DWS v1.0.72](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/tag/v1.0.72) 适合只使用官方稳定版的用户。可继续使用原有 DWS 功能。这个版本没有 `dev runner` 命令，即使命中灰度，也无法借此版本连接本机、派单或续聊。

有人要求安装时，先告知以上限制，保留原有 DWS 和连接，不下载其他版本、不注册节点、不发送测试消息。只问本机版本时可用 `DWS_NO_UPDATE_CHECK=1 dws version` 只读核对。没有安装时无需为了查询而安装。

已经装有更新版本时，以实际版本和对应发行说明为准，不降级。需要试用时说明可向分发人索取官方 Beta 指南。用户选定后再按对应指南处理。
