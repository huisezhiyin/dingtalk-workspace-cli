# 使用 Orca Chat

1. 打开本机 Orca，从设置安装 CLI。在 Orca 中打开连接所用目录。通过 `orca worktree show --environment local --worktree "path:$work" --json` 验证。目标不明确时不自动换工作区。
2. 运行 `orca agent installed --environment local --worktree "path:$work" --json`。按用户指定、已有明确配置、唯一默认或唯一候选确定实际 ID，设为 `orca_id`。存在歧义时展示可用项。
3. 回到[接入步骤](onboarding.md)，用 `--channel orca --agent "$orca_id"`。例如 Codex 为 `codex`，OpenCode 2 为 `opencode2`。一个节点绑定一个 Chat Agent。不同 Agent 使用不同名字。审批由 Orca 管理，保持 Orca 和连接终端运行。
