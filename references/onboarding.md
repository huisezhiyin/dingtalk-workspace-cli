# 首次接入或重连

先说明任务以本机 Agent 的权限运行。试用包需要 Apple 芯片、macOS 15+ 和 jq。已在线先核对连接，能复用就直接给用法。仅检查时用现有可信的 DWS 和下方只读命令，不下载、不注册、不添加目录。

## 准备

首次接入用[个人 Fork 试用包](https://github.com/huisezhiyin/dingtalk-workspace-cli/releases/tag/orca-preview-20261213-df3c777)。包名和随包示例目录沿用早期 Orca 命名，直连无需 Orca。使用包内的 dws-runner，不运行包里的 Orca 快捷启动器，不替换系统 dws。

```sh
(
  set -eu
  helper="$(mktemp -d)/setup.zsh"
  curl -q -fsSL --proto '=https' --proto-redir '=https' --max-time 45 \
    https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/8cbd23932acbdc6afdd144a0dbbd7451d4785979/scripts/setup.zsh -o "$helper"
  printf '%s  %s\n' 87e3d980a4d9607c2b3a5e833924df31c2876cde76a65ee34c4016cd0f97d88a "$helper" | shasum -a 256 -c -
  printf 'helper=%s\n' "$helper"
  /bin/zsh -f "$helper" prepare
)
```

记录脚本绝对路径为 helper，最后一行目录为 dir。脚本校验压缩包、二进制及本地签名，已安装时复核复用。试用包未经 Apple 公证，校验失败或系统阻止时停止，保留原文件和安全保护。

## 选身份、节点和渠道

1. 用 `"$dir/dws-runner" profile list -f json` 核对 active 身份。将小钉单聊对应条目的真实 .profile 设为 profile。多个候选、无权限或切换时看 references/organizations.md。仅显示企业、姓名和必要尾号。
2. 用 `"$dir/dws-runner" --profile "$profile" dev runner list --include-offline -f json` 查所有渠道。对照这台机器的连接窗口或登录项，核实身份、节点、渠道、目录及任务。若唯一匹配且已就绪，复用并按 references/usage.md 回复。同名归属不清、有任务或设置冲突时停下核对。显式 bindingId 按 references/nodes.md 处理。
3. 用 `/bin/zsh -f "$helper" detect --profile "$profile"` 查看 installedChannels。选定渠道后将其 ID 设为 channel，如 codex、claudecode 或 opencode。明确指定的工具缺失就提示用户。多个工具难以区分时看 references/channels.md。仅选 orca 时读 references/orca.md。
4. 用户指定目录用实际绝对路径，否则重连沿用原目录，首次试用用 `work="$dir/Orca-Demo"`。示例目录也有本机权限。不要把真实项目作为默认试验场。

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
