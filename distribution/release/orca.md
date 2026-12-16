# 通过 Orca 连接（Bots 主 Bot 模式 与 Chat 模式）

只在用户选择 Orca 或明确复用 Orca 节点时读取。官方 `@VERSION@` 已原生支持 Orca Chat 与本机 Orca Bots：一个 Orca 节点同时支持本机 Orca Bots 自动发现（约 5 秒免重启感知新增或更新）与按名调度，不需要为每个 Bot 单独注册节点，也不额外占 10 个名额。权限、模型和连接器全部由本机 Orca 管理，不接受 DWS 权限覆盖，也不跨配对电脑调度远程 Bot。缺少 CLI 时引导用户从 Orca 设置安装。

> 参数区分：随包脚本 `setup.zsh` 用 `--bot` 指定主 Bot、用 `--agent` 指定普通 Chat Agent；若直接调用底层 `dws` / `dws-runner` CLI，**裸 `--channel orca` 保留普通 Orca Chat**，必须显式传 `--orca-bot <主Bot名或ID>` 才进入默认主 Bot Home 模式。

## 方式一：Orca Bots 默认主 Bot 模式（推荐：用于在小钉里开发、调试和调度 Orca Bots）

适合要在千问小钉里直接通过主 Bot 提议创建新 Bot（`orca bot create --offer`）、默认复用 Bot Home 连续对话开发和调试，以及按名调度本机其他 Bots 的场景。

1. 确认 Orca 已运行，且在 Orca `Settings › Bots` 开启了 `Enable bots`、本机至少已有 1 个未暂停 Bot。
2. 用 `orca bot list --environment local --json` 核对本机未暂停 Bot（仅看 `server == null` 且 `paused != true` 的本地 Bot）：
   - 仅 1 个时自动选用；
   - 多个且用户未指定时，列出本机未暂停 Bot 的名称、Agent 与专长（`specialty`），**优先建议选通用 Bot（无特定专长限制）作为默认主 Bot**，请用户选 1 个（记为 `orca_bot`）。
3. 无需强行把默认桥接目录加进 Orca worktree（未打开目录时收件终端会自动回退到已打开的本机工作区）。不要传 `--agent`、`--agent-model` 或权限覆盖参数，保留 Bot 自己的默认模型与 Home 会话。
4. 回到接入步骤，设 `channel=orca`，将 `orca_bot` 传给脚本 `--bot "$orca_bot"`（仅 1 个未暂停 Bot 时脚本会自动探测并代传底层 `--orca-bot`），默认节点名 `Orca-Bots`。预检与启动命令会自动剥离父级 `ORCA_AGENT_SESSION_ID` 等环境变量，并还原 Orca 会话覆写的临时目录（`TMPDIR`），支持直接在 Orca 内的 AI 会话里安全启动。

## 方式二：普通 Orca Chat 模式（如指定 Codex / OpenCode 2 Chat）

适合希望默认走指定 Agent 的普通 Orca Chat 会话（开启 Bots 时仍可指名调度该电脑上的 Orca Bots；但普通 Chat 自身不能直接执行 `orca bot create --offer`）。

1. 确认 Orca 已运行。用 `orca worktree show --environment local --worktree "path:$work" --json` 检查所选目录。仅在首次接入、新建的 `Orca-DingTalkQ-Bridge` 目录返回 `selector_not_found` 时，用 `orca repo add --environment local --path "$work" --kind folder --json` 加入后复查。其他目录由用户明确指定并授权添加。
2. 用 `orca agent installed --environment local --worktree "path:$work" --json` 核对内部 Agent 的实际 ID。按用户指定、`DWS_ORCA_AGENT`、目录唯一默认值、唯一可用项的顺序选择。没有匹配就停下，默认值不唯一再询问。
3. 回到接入步骤，设 `channel=orca`，`orca_id` 为实际 ID，传给脚本 `--agent "$orca_id"`（与 `--bot` 互斥）。例如用户说“用 Orca 里的 OpenCode 2，节点叫家里Mac”对应 `--channel orca --agent opencode2 --name 家里Mac`。

## 能力边界与切换核对

- 当前版本为“小钉主动派单 → 本机 Orca 执行 → 回传结果”；**暂不包含本机 Bot 自主/定时任务完成后的主动通知推送**。
- 路由信息留在参数里，任务正文按用户原话发送。切换主 Bot 或内部 Agent 前核对旧任务和原连接，推荐分开取名，旧会话继续由原节点处理。检查实际 Chat 或 Bot 会话的本轮回复，不读取会话数据库。
