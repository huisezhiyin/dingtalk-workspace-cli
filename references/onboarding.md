# 首次接入或重连

先说明任务以本机 Agent 的权限运行。试用包需要 Apple 芯片、macOS 15+ 和 jq。已在线先核对连接，能复用就直接给用法。仅检查时用现有可信的 DWS 和下方只读命令，不下载、不注册、不添加目录。

## 已有本地完整 Skill

已校验的本地 Skill 自带 scripts/setup.zsh 时优先用它，先执行 prepare 并记录目录。已有连接先按下文核实复用。新接入只传已知条件，单一有效身份和唯一默认 Agent 都不再询问。用户只说“把这台电脑接到小钉”且尚无目标时，用 `check --channel auto`。用户说“把 Orca 接到钉钉的小钉，叫 orca1”时用 `check --org 钉钉 --channel orca --name orca1`。检查和启动沿用同一身份、渠道、目录与 Agent。预检失败看具体原因，不猜另一个企业。仅拿到网页链接时用下方固定版本。

## 准备

首次接入用[个人 Fork 试用包](https://github.com/huisezhiyin/dingtalk-workspace-cli/releases/tag/orca-preview-20261214-1762bf4)。直连无需启动 Orca。使用包内的 dws-runner，不运行包里的 Orca 快捷启动器，不替换系统 dws。

```sh
(
  set -eu
  helper="$(mktemp -d)/setup.zsh"
  curl -q -fsSL --proto '=https' --proto-redir '=https' --max-time 45 \
    https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/cdf2778c50b8457047bc9a4f39527d3898359f8c/scripts/setup.zsh -o "$helper"
  printf '%s  %s\n' d2308b002734b24b5cd14733c7fd72e8260e7947e6e607cd6ba5f3a8754dd8eb "$helper" | shasum -a 256 -c -
  printf 'helper=%s\n' "$helper"
  /bin/zsh -f "$helper" prepare
)
```

记录脚本绝对路径为 helper，最后一行目录为 dir。脚本校验压缩包、二进制及本地签名，已安装时复核复用。试用包未经 Apple 公证，校验失败或系统阻止时停止，保留原文件和安全保护。

## 选身份、节点和渠道

1. 用 `"$dir/dws-runner" profile list -f json` 核对 active 身份。将小钉单聊对应条目的真实 .profile 设为 profile。多个候选、无权限或切换时看 references/organizations.md。仅显示企业、姓名和必要尾号。
2. 用 `"$dir/dws-runner" --profile "$profile" dev runner list --include-offline -f json` 查所有渠道。对照这台机器的连接窗口或登录项，核实身份、节点、渠道、目录及任务。若唯一匹配且已就绪，复用并按 references/usage.md 回复。同名归属不清、有任务或设置冲突时停下核对。显式 bindingId 按 references/nodes.md 处理。
3. 用 `/bin/zsh -f "$helper" detect --profile "$profile"` 查看 installedChannels。主力推荐使用 Orca（支持 OpenCode 2 / Codex）；直连可选 codex、claudecode、qoder 等（OpenCode 请通过 Orca 接入）。明确指定的工具缺失就提示用户。多个工具难以区分时看 references/channels.md。
4. 用户指定目录就用其绝对路径。已有连接沿用原目录，保留原来的 Orca-Demo、节点名及会话。首次使用时，在用户授权的安装目录里新建空工作区，保持名称稳定。不要自动移动旧项目或覆盖文件。示例目录也有本机权限。

```zsh
work="$HOME/Library/Application Support/DingTalkQ/Runner"
if [[ $channel == orca ]]; then work="$HOME/Library/Application Support/DingTalkQ/Orca-DingTalkQ-Bridge"; fi
mkdir -p "$work"
```

确定 work 后，只有 Orca 渠道再按 references/orca.md 核对工作区和内部 Agent。

## 先检查再启动

在 zsh 中将变量设为上述实际值。node 取用户指定名或重连原名，新建可留空。orca_id 只用于已选定的 Orca 内部 Agent。每一步成功再继续。

```zsh
opts=(--profile "$profile" --channel "$channel" --workdir "$work")
if [[ -n ${node:-} ]]; then opts+=(--name "$node"); fi
if [[ $channel == orca && -n ${orca_id:-} ]]; then opts+=(--agent "$orca_id"); fi
/bin/zsh -f "$helper" check "${opts[@]}"
```

记录预检打印的真实节点名为 node。默认名或 Orca 内部 Agent 由预检确定时，将结果显式补入启动参数，避免切换终端后改变。保留逐参数引用。

- 用户要求连接时，在能保留的独立终端执行 `/bin/zsh -f "$helper" start "${opts[@]}"`。这会注册并前台接单。无法保持进程时给用户可直接执行的命令。明确要求登录自启时改看 references/autostart.md。
- 在另一个终端执行 `/bin/zsh -f "$helper" status --profile "$profile" --name "$node"`，每 3 秒查一次，最多 60 秒。只在唯一同名节点的渠道和工作目录符合预期、online=true 且 state=ready 时按 references/usage.md 回复。超时或中途退出按 references/troubleshooting.md 定位，不循环注册。
