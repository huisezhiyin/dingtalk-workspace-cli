**面向钉钉内部全员（企业AI事业部）的正式接入指南。** 使用 [DWS 官方稳定版 @VERSION@](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/tag/@VERSION@)（Apple 官方签名包，独立目录安装，不修改系统 `dws`）。钉钉组织双端灰度已全员开通，无需单独申请白名单，也无需升级小钉模板。

支持两类本机能力：
- **直连本机 Agent**：Codex、Claude Code、Qoder、QoderWork、CodeBuddy、WorkBuddy、Pi（无需安装 Orca）。
- **Orca Chat 与原生 Orca Bots**：普通 Orca Chat（如 Codex、OpenCode 2），以及单节点发现多 Bot、按名派单、默认主 Bot Home 连续对话和在小钉单聊提议新建 Bot（需在 Orca 桌面点卡确认）。

> 边界提示：当前版本为“小钉派单 → 本机执行 → 回传结果”，暂不含 Bot 自主/定时任务完成后的主动推送。阿里巴巴组织请等待 `dws-ali` 同步后的阿里专版 Skill，不要混用本指南。

把下方任一句交给目标 Mac 上的 AI 助手即可，无需手动下载。

- **推荐给 Orca 用户（接入本机 Orca 主 Bot，开箱调度/调试 Bots）**：

> 请按 https://github.com/huisezhiyin/dingtalk-workspace-cli/blob/@NAME@/SKILL.md 通过本机 Orca 主 Bot 接入钉钉企业的小钉。保留已有连接，告诉我节点名以及怎么在小钉里调度和新建 Bot。

- **通用接入（自动选择本机 Codex / Claude Code / Qoder 或 Orca）**：

> 请按 https://github.com/huisezhiyin/dingtalk-workspace-cli/blob/@NAME@/SKILL.md 自动选择本机工具，接入钉钉企业的小钉。保留已有连接，告诉我节点名和怎么用。

一键脚本适用于 macOS（Apple 芯片或 Intel Mac）与 `jq`。Windows / Linux 用户可直接从 [官方 @VERSION@ Release](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/tag/@VERSION@) 安装 `dws` 后按命令行接入：`dws --profile <corpId:userId> dev runner connect --channel <渠道> --agent-workdir <目录>`（裸 `--channel orca` 为普通 Orca Chat，显式加 `--orca-bot <主Bot名或ID>` 为 Orca 主 Bot 模式）。
