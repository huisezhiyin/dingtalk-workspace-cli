# 选择本机工具

先复用符合要求的已有节点。新建连接时按下面的顺序选工具。

1. 用户点名工具或连接方式时先核对该选项。说“用 Codex”时检查本机 Codex CLI；说“用 Orca Bots / Orca 主 Bot”时走 Orca 主 Bot 模式；说“用 Orca 里的 Codex / OpenCode 2”时检查 Orca Chat。指定项不可用时说明原因，换方式前先问用户。
2. 未指定时，用 `detect` 返回的 `installedChannels` 和下表取交集。`detectedChannel` 只提示当前宿主。检测到命令后还要核对可执行性和登录状态。Orca 先列成一个选项，选中它后再核对本机 Bots 或工作区内的 Agent。
3. 只有一个可用选项就用它。多个且用户要求自动接入时，沿用已有明确渠道配置，其次选检测到的当前宿主。仍有多个等价候选时，按下表顺序选第一个已安装且已就绪的工具，告知选择。未要求自动接入时只问一次，例如“检测到 Codex、Claude Code 和 Orca，想用哪个接入小钉？”只列实际候选。没有候选时说明需要先在本机装好并登录一个受支持的工具。
4. 选定后将下表中的具体 `--channel` 传给脚本，检查和启动保持一致。不要用 `--channel auto` 替用户在多个选项中做决定。

| 用户的选择 | 脚本参数（`setup.zsh`） | 首次默认名 |
| --- | --- | --- |
| Codex | `--channel codex` | DingTalkQ-codex |
| Claude Code | `--channel claudecode` | DingTalkQ-claudecode |
| Qoder、QoderWork | `--channel qoder` 或 `--channel qoderwork` | DingTalkQ-渠道ID |
| CodeBuddy、WorkBuddy、Pi | `--channel codebuddy`、`--channel workbuddy` 或 `--channel pi` | DingTalkQ-渠道ID |
| 通过 Orca 主 Bot 接入（推荐开发/调度 Orca Bots） | `--channel orca --bot <主Bot名或ID>` | Orca-Bots |
| 通过 Orca 使用 Codex Chat | `--channel orca --agent codex` | Orca-Codex |
| 通过 Orca 使用 OpenCode 2 Chat | `--channel orca --agent opencode2` | Orca-OpenCode2 |

OpenCode 统一通过 Orca 接入（`--channel orca --agent opencode2`），不提供直连 OpenCode 通道。使用 `setup.zsh --channel orca` 未指定 `--agent` 且本机已有 Orca Bot 时，脚本会自动探测并代传底层 CLI 参数 `--orca-bot`（多个未暂停 Bot 时列出候选请用户指定 `--bot`）；若直接调用底层 `dws` CLI，裸 `--channel orca` 会保留普通 Chat，需显式传 `--orca-bot` 才进主 Bot 模式。只有普通 Orca Chat 模式需要额外检查工作区是否在 Orca 打开。直连不传 `--agent` 或 `--bot`，沿用本机模型和审批配置。已有 `DWS_AGENT_MODEL` 等覆盖项可能影响选择（Orca 主 Bot 模式不允许 `DWS_AGENT_MODEL`），不回显配置值，不代改。

DWS 还列出 gemini 和 custom。前者走 API，需要本地授权和具体模型名，后者执行自定义命令。此接入脚本不自动启动这两类。不要把自然语言拼进命令，不读取或索取密钥，不擅自替换执行方式。
