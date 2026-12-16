# 卡在哪里

只处理当前失败的一步。告诉用户卡点和下一步，不粘贴原始日志、完整账号、密钥或私人内容。

| 现象 | 先做什么 |
| --- | --- |
| 下载或校验失败 | 核对系统、架构和脚本版本，确认能访问 GitHub Release。保留已有文件，不跳过校验或关闭系统保护。 |
| 没有有效账号或未登录 | 在本机终端执行 `"$dir/dws-runner" auth login` 登录钉钉（企业AI事业部）后重新查询 `profile list -f json`。 |
| 列表为空、换企业后找不到 | 核对单聊、账号和查询用的 profile，再查离线列表。看 [换企业或账号](organizations.md)。 |
| 未匹配到有效账号 | `setup.zsh --profile` 须用 `dws-runner profile list -f json` 中 active 条目的真实 `.profile`（`corpId:userId`）。钉钉企业名可用 `--org 钉钉`（对应企业AI事业部）。多账号时选定真实 ID，两个参数不能同时传。 |
| 助手报告 Linux 容器不支持安装 | 请在目标 Mac 上能运行本机命令的 AI 助手里打开[接入指南](../SKILL.md)。容器的系统信息不能用来判断用户的 Mac 是否兼容。 |
| 当前账号无可见指令、GRAY_NOT_ENABLED | 钉钉组织（企业AI事业部）已全员开通双端灰度。先核对当前 active 身份是否确为企业AI事业部；若只有 `connect --dry-run` 报错，先用同一身份在线查 `dev runner list` 和 `detect`。其他组织被拒绝时核对灰度，不要反复安装或切企业；阿里组织请等 `dws-ali` 同步后的阿里专版。 |
| 应用未授权或能力未开通 | 告知是哪家企业、哪个环节拒绝，停在当前身份。不要自行改灰度。 |
| 同名、绑定冲突或名额已满 | 核对旧名称、渠道、原绑定和任务。按 [节点管理](nodes.md) 说明可选操作。 |
| 探测不到指定工具 | 在同一终端确认工具已安装、可执行且已登录。直连无需启动 Orca。 |
| 启动后不在线 | 核对进程、终端错误、登录项和心跳。不要反复注册。 |
| 在 Orca/沙箱会话里启动后约 10 秒报 `STREAM_EXIT` / `bus child reported startup failure` | 会话覆写的隔离 `TMPDIR`（如 `/tmp/oacp-*`）与本机已运行的 `dws` 事件总线所在系统临时目录不一致并触发锁冲突。确认通过本版 `setup.zsh` 启动，或在直接调用 `dws` 前将 `TMPDIR` 还原为 `$(/usr/bin/getconf DARWIN_USER_TEMP_DIR)` 后重试。 |
| 在线但没收到回复 | 核对是否指名正确节点、是否等待本机审批以及任务状态。查本轮结果后再决定是否重试。 |
| [Orca] 消息已受理，但未能确认本轮结果 | 先在 Orca 原 Chat 核对结果和待审批项，避免重复执行。再按[升级旧连接](onboarding.md#升级旧连接)核查实际运行的进程，避免仍在跑旧版 `dws-daemon` 或旧 Beta/预览包。 |
| 查不到 Orca Bots 或提示未开启 | 确认实际运行进程是官方 `@VERSION@`（而非旧版 Beta/v1.0.72）、账号属于钉钉组织（企业AI事业部），且本机 Orca 已开启 `Settings › Bots › Enable bots`、目标 Bot 在本机且未暂停；提议新建 Bot 需用主 Bot 模式（脚本 `--bot` / CLI `--orca-bot`），并在 Orca 桌面点一次「创建 bot」卡片，约 5 秒自动发现。 |
| 续聊变成新会话或提示 Bot 会话已关闭 | 停止重派，核对原绑定和会话标识，见 [续聊指南](sessions.md)；原 Bot 会话无法恢复时需明确说“新开会话”。 |
