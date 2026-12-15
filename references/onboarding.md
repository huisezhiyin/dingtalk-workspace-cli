# 首次接入或重连

先说明任务以本机 Agent 的权限运行。在用户要接入的 Mac 上确认 Apple 芯片、macOS 15+ 和 jq。若当前仅能在云端或容器中执行命令，停止安装，按 [Skill 首页](../SKILL.md) 提示用户转到 Mac 上的 AI 助手。已在线先核对连接，能复用就直接给用法。仅检查时用现有可信的 DWS 和下方只读命令，不下载、不注册、不添加目录。

## 已有本地完整 Skill

本地 Skill 自带的 scripts/setup.zsh 与下方 SHA-256 一致时可直接使用。否则按下方步骤获取固定版本。执行 prepare 并记录目录。已有连接先核实版本和能否复用。检查和启动沿用同一身份、渠道、目录与 Agent。预检失败看具体原因，不猜另一个企业。

## 准备

各渠道共用[同一个 DWS 试用包](https://github.com/huisezhiyin/dingtalk-workspace-cli/releases/tag/orca-preview-20261215-95868df)。包名带有 Orca，直连 Codex、Claude Code、Qoder 等工具时无需安装或启动 Orca；同时已内置**原生 Orca Bots（默认主 Bot Home 路由、5 秒自动发现、未打开工作区回退、跨 TMPDIR 事件总线自动发现、事件流先就绪再注册与只读地址解析重试）**、Orca Chat（含 OpenCode 2）及各直连渠道。使用包内的 `dws-runner`，不替换系统 `dws`。

```sh
(
  set -eu
  helper="$(mktemp -d)/setup.zsh"
  curl -q -fsSL --proto '=https' --proto-redir '=https' --max-time 45 \
    https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/61b577b1553b1cb677c51ff894f289f0cd67c4a0/scripts/setup.zsh -o "$helper"
  printf '%s  %s\n' bc64588dc80b9a6a5f4d34514bddf76124f3dfbb9cc2d85ad3c41ad213c8747f "$helper" | shasum -a 256 -c -
  printf 'helper=%s\n' "$helper"
  /bin/zsh -f "$helper" prepare
)
```

记录脚本绝对路径为 helper，最后一行目录为 dir。`prepare` 会校验压缩包、二进制及本地签名（已安装时复核复用），同时将校验通过的脚本落盘到稳定路径 `$HOME/Library/Application Support/DingTalkQ/Orca/setup.zsh`，后续在独立终端复连可直接复用该路径。试用包未经 Apple 公证，校验失败或系统阻止时停止，保留原文件和安全保护。在带沙箱的 AI 助手（如 Orca / Codex 会话）中执行时，读取本机 Orca 运行态和写入 `DingTalkQ` 目录需要放行本机命令权限。

## 选身份、节点和渠道

1. 用 `"$dir/dws-runner" profile list -f json` 核对 active 身份。将小钉单聊对应条目的真实 `.profile`（`corpId:userId`）设为 profile。脚本的 `--profile` 不接受企业名。钉钉只有一个有效账号时，可用 `--org 钉钉` 替代脚本的 `--profile "$profile"`，两者二选一。多个候选或切换时看 references/organizations.md。仅显示企业、姓名和必要尾号。
2. 用 `"$dir/dws-runner" --profile "$profile" dev runner list --include-offline -f json` 查所有渠道。对照这台机器的连接窗口或登录项，核实身份、节点、渠道、目录及任务。若唯一匹配且已就绪，复用并按 references/usage.md 回复。同名归属不清、有任务或设置冲突时停下核对。显式 bindingId 按 references/nodes.md 处理。
3. 用 `/bin/zsh -f "$helper" detect --profile "$profile"` 查看 `installedChannels`，按[选择本机工具](channels.md)核实可用项。用户已指定就按指定项检查，要求自动接入就按指南选取。设置具体的 `channel`，直连 Codex 用 `codex`，Claude Code 用 `claudecode`，Qoder 用 `qoder`。直连跳过 Orca 检查，不传 `--agent`。
4. 用户指定目录就用其绝对路径。已有连接沿用原目录，保留原来的 Orca-Demo、节点名及会话。首次使用时，在用户授权的安装目录里新建空工作区，保持名称稳定。不要自动移动旧项目或覆盖文件。示例目录也有本机权限。

```zsh
work="$HOME/Library/Application Support/DingTalkQ/Runner"
if [[ $channel == orca ]]; then work="$HOME/Library/Application Support/DingTalkQ/Orca-DingTalkQ-Bridge"; fi
mkdir -p "$work"
```

确定 work 后，只有 Orca 渠道再按 [Orca 指南](orca.md) 核对工作区和内部 Agent。

用脚本的 `check` 做预检。`connect --dry-run` 只读灰度缓存，单独返回 `gray_not_enabled` 时先用同一身份查询 `dev runner list` 和 `detect`。这两项查询也提示“当前账号无可见指令”时，核对单聊企业和账号，再联系内测负责人确认 DWS 的 `dev runner` 灰度。开通后从查询节点继续。

## 升级旧连接

下载新包不会更新正在运行的 `dws-daemon`。若仍在跑旧版，尤其是收到“[Orca] 消息已受理，但未能确认本轮结果”时，先查看原 Chat 的执行结果和待审批项，不重复派单。

1. 核对对应进程或登录项的可执行文件路径、企业、节点名、工作目录和主 Bot / 内部 Agent。当前试用包是 `DWS-Orca-Mac-arm64-95868df`。保留旧目录和会话。
2. 确认该节点没有活动任务且获准停机后，按原启动方式只停这个连接。前台和登录项见 [停止说明](autostart.md)，旧守护进程用原管理工具停。无法确定归属时先不要停，也不要批量杀进程。
3. 回读确认旧连接已离线或停用。用上方校验过的脚本和原参数执行下方检查、启动和状态核对。若原来使用登录项，先核对其路径，避免下次登录又拉起旧包。

## 先检查再启动

在 zsh 中将变量设为上述实际值。`node` 取用户指定名或重连原名，新建可留空。Orca 主 Bot 模式传 `orca_bot`（`--bot`），普通 Orca Chat 模式传 `orca_id`（`--agent`），二者互斥。每一步成功再继续。比如用户要用本机 Orca 主 Bot 接入钉钉，唯一钉钉身份下的预检命令是 `/bin/zsh -f "$helper" check --org 钉钉 --channel orca --bot "$orca_bot" --workdir "$work"`（仅 1 个未暂停 Bot 时可省略 `--bot`）；直连 Codex 且节点叫办公Mac 时为 `/bin/zsh -f "$helper" check --org 钉钉 --channel codex --name 办公Mac --workdir "$work"`。通用流程如下。

```zsh
opts=(--profile "$profile" --channel "$channel" --workdir "$work")
if [[ -n ${node:-} ]]; then opts+=(--name "$node"); fi
if [[ $channel == orca && -n ${orca_bot:-} ]]; then
  opts+=(--bot "$orca_bot")
elif [[ $channel == orca && -n ${orca_id:-} ]]; then
  opts+=(--agent "$orca_id")
fi
/bin/zsh -f "$helper" check "${opts[@]}"
```

记录预检打印的真实节点名为 node。默认名或 Orca 内部 Agent 由预检确定时，将结果显式补入启动参数，避免切换终端后改变。保留逐参数引用。

- 用户要求连接时，在能保留的独立终端执行 `/bin/zsh -f "$helper" start "${opts[@]}"`（`prepare` 后也可直接用稳定路径 `"$HOME/Library/Application Support/DingTalkQ/Orca/setup.zsh"`）。这会注册并前台接单。若当前在 AI 会话内以后台任务临时拉起，需提醒用户连接随会话或终端生命周期保持；需要长期常驻时切到独立终端，或在用户明确授权后改看 references/autostart.md 配置登录自启。无法保持进程时给用户可直接执行的命令。
- 在另一个终端执行 `/bin/zsh -f "$helper" status --profile "$profile" --name "$node"`，每 3 秒查一次，最多 60 秒。只在唯一同名节点的渠道和工作目录符合预期、`online=true` 且 `state=ready`，并且启动进程仍在运行、已输出“已连接”提示（或短间隔复核未退出，避免刚注册尚未建流的假阳性）时按 references/usage.md 回复。超时或中途退出按 references/troubleshooting.md 定位，不循环注册。

## 连接后的自动验收

新节点和复用节点都适用。用户已授权通过 DWS 单聊发两条测试消息时，节点就绪后继续[自动自测](selftest.md)。保留前台连接，在另一终端执行。复用节点时从已知启动参数核对工作目录绝对路径和 Agent，不靠目录名猜路径。只读检查或仅要求安装时不派单。
