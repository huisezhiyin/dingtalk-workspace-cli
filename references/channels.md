# 选择本机工具

先尊重用户点名的节点或执行方式。新接入优先推荐 Orca Chat，按 references/orca.md 核对目录内可用的 Agent。多个候选时只列可用项，结合企业和账号一次问清。detectedChannel 是线索，installedChannels 只说明检测到了依赖。

| 用户的选择 | 脚本参数 | 首次默认名 |
| --- | --- | --- |
| 通过 Orca 使用 OpenCode 2（推荐） | `--channel orca --agent opencode2` | Orca-OpenCode2 |
| 通过 Orca 使用 Codex（推荐） | `--channel orca --agent codex` | Orca-Codex |
| 明确要求直连 Codex | `--channel codex` | DingTalkQ-codex |
| Claude Code | `--channel claudecode` | DingTalkQ-claudecode |
| Qoder、QoderWork | `--channel qoder` 或 `--channel qoderwork` | DingTalkQ-渠道ID |
| CodeBuddy、WorkBuddy、Pi | `--channel codebuddy`、`--channel workbuddy` 或 `--channel pi` | DingTalkQ-渠道ID |

OpenCode 统一通过 Orca 接入（`--channel orca --agent opencode2`），不提供直连 OpenCode 通道。只有 Orca 需要额外检查 Chat 和目录。直连不传 --agent，沿用本机模型和审批配置。已有 DWS_AGENT_MODEL 等覆盖项可能影响选择，不回显配置值，不代改。指定模型先核对相应工具能否使用，无法确认时明确说未验证。

DWS 还列出 gemini 和 custom。前者走 API，需要本地授权和具体模型名，后者执行自定义命令。此接入脚本不自动启动这两类。不要把自然语言拼进命令，不读取或索取密钥，不擅自替换执行方式。
