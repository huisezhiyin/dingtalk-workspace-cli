# 选择工具

复用匹配的就绪节点。用户点名时用指定工具，不可用时说明原因，不改派。直连只需本机 CLI 可执行且已登录。按 `detect` 的 `installedChannels` 和下表取交集，结合实际登录状态验证。Orca 另查本机 CLI 和工作区。

| 工具 | 脚本参数 |
| --- | --- |
| Codex | `--channel codex` |
| Claude Code | `--channel claudecode` |
| Qoder、QoderWork | `--channel qoder` 或 `--channel qoderwork` |
| CodeBuddy、WorkBuddy、Pi | `--channel codebuddy`、`--channel workbuddy` 或 `--channel pi` |
| Orca Chat | `--channel orca --agent codex` 或 `--channel orca --agent opencode2` 等实际 ID |

只有一个候选时直接用。多个候选且用户要求自动选择时，先看已有明确配置，再看检测到的宿主，最后按表中顺序取首个就绪项，说明选择。没有要求自动选择时仅就可用项询问一次。预检和启动传具体渠道。OpenCode 通过 Orca Chat 使用。本指南保留本机模型、权限和审批设置。
