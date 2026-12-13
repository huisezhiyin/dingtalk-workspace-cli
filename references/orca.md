# 通过 Orca Chat 连接

只在用户选择 Orca 或明确复用 Orca 节点时读取。本版针对本地 Chat，权限由 Orca 管理。保留用户本机模型和网络设置，不接 Bot 或 Terminal。缺少 CLI 时引导用户从 Orca 设置安装。

1. 确认 Orca 已运行。用 `orca worktree show --environment local --worktree "path:$work" --json` 检查所选目录。仅在首次接入、新建的 Orca-DingTalkQ-Bridge 目录返回 selector_not_found 时，用 `orca repo add --environment local --path "$work" --kind folder --json` 加入后复查。其他目录由用户明确指定并授权添加。
2. 用 `orca agent installed --environment local --worktree "path:$work" --json` 核对内部 Agent 的实际 ID。按用户指定、DWS_ORCA_AGENT、目录唯一默认值、唯一可用项的顺序选择。没有匹配就停下，默认值不唯一再询问。
3. 回到接入步骤，设 channel=orca，orca_id 为实际 ID。用户说“用 Orca 里的 OpenCode 2，节点叫家里Mac”对应 `--channel orca --agent opencode2 --name 家里Mac`。路由信息留在参数里，任务正文按用户原话发送。
4. 切换内部 Agent 前核对旧任务和原连接。推荐分开取名，旧 Chat 继续由原节点和 Agent 处理。检查实际 Chat 的本轮回复，不读取会话数据库。
