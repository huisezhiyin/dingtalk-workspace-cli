# 通过 Orca 连接（Chat 与 Bots）

只在用户选择 Orca 或明确复用 Orca 节点时读取。一个 Orca 节点同时支持本机 Orca Chat 和该电脑上的全部本机 Orca Bots，不需要为每个 Bot 单独注册节点，也不额外占 10 个名额。权限、模型和连接器全部由本机 Orca 管理，不接受 DWS 权限覆盖，也不跨配对电脑调度远程 Bot。缺少 CLI 时引导用户从 Orca 设置安装。

1. 确认 Orca 已运行。用 `orca worktree show --environment local --worktree "path:$work" --json` 检查所选目录。仅在首次接入、新建的 Orca-DingTalkQ-Bridge 目录返回 selector_not_found 时，用 `orca repo add --environment local --path "$work" --kind folder --json` 加入后复查。其他目录由用户明确指定并授权添加。
2. 用 `orca agent installed --environment local --worktree "path:$work" --json` 核对内部 Agent 的实际 ID。按用户指定、DWS_ORCA_AGENT、目录唯一默认值、唯一可用项的顺序选择。没有匹配就停下，默认值不唯一再询问。
3. 如需在小钉里发现并调度本机 Orca Bots，除本机 Orca 需在 `Settings › Bots` 开启 `Enable bots`（目标 Bot 未暂停）外，还需升级至包含 Orca Bots 能力的 `dws-runner`（旧版 `1762bf4` 预览包仅支持 Orca Chat；现阶段依赖开发分支 `wuyue/orca-bots-20261214` 构建，正式发包时统一切换下载地址与校验值）并由服务端开启 `orcaBots` 灰度。灰度关闭时客户端不会发现或上传本机 Bot 清单；开启后无需设置 `DWS_ORCA_BOT` 或 `DWS_ORCA_TERMINAL`，节点会异步发现本机 Bots 清单并在首次调度 Bot 时懒创建共享收件终端。
4. 回到接入步骤，设 channel=orca，orca_id 为实际 ID。用户说“用 Orca 里的 OpenCode 2，节点叫家里Mac”对应 `--channel orca --agent opencode2 --name 家里Mac`。路由信息留在参数里，任务正文按用户原话发送。
5. 切换内部 Agent 前核对旧任务和原连接。推荐分开取名，旧 Chat 继续由原节点和 Agent 处理。检查实际 Chat 或 Bot 会话的本轮回复，不读取会话数据库。
