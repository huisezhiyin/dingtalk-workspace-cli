# 首次接入或重连

本指南使用钉钉内部正式版 `v1.0.73`，适用于 macOS（Apple 芯片或 Intel Mac）、zsh 和 jq。任务使用本机 Agent 的权限。需要同一企业的小钉单聊、Local Runner 灰度和可用的 DWS 账号（钉钉组织 / 企业AI事业部已全员开通双端灰度，无需升级小钉模板）。需要企业专用凭证或企业发行包（如阿里 `dws-ali`）时，沿用企业版流程，不用公开包替换。

## 先核对现有连接

仅检查状态时，用现有可信客户端查询，不安装、不写目录。确认启动命令或登录项中的二进制版本、身份、节点、渠道、工作目录和任务。版本与目标一致且节点就绪时可直接复用。发现其他版本的在线节点时说明差异，保留原进程，不把安装新包当作升级成功。不能确认归属时先核对。

## 准备独立客户端

安装时在本 Skill 根目录执行。只有链接时先按[首页](../SKILL.md)自动取得并校验同版指南，进入输出的 `skill_dir`。只用随包脚本。校验失败就停下。系统 `dws` 保持原样。

```zsh
(
  set -eu
  helper="$PWD/scripts/setup.zsh"
  printf '%s  %s\n' 405853d70b635ec6c8ef280f2a18799dec564716c2ba1896bf3ef9f599f69c42 "$helper" | /usr/bin/shasum -a 256 -c -
  printf 'helper=%s\n' "$helper"
  /bin/zsh -f "$helper" prepare
)
```

记录输出中的 `helper` 绝对路径和最后一行安装目录 `dir`。后续沿用这两个值。脚本校验下载包、二进制 SHA-256 和本机签名。复用时重新校验。系统阻止时停下，不绕过保护。

## 选择企业和工具

1. 运行 `"$dir/dws-runner" profile list -f json`，按[账号指南](organizations.md)将目标 active 条目的真实 `.profile` 设为 `profile`。尚未登录钉钉（企业AI事业部）时先在本机终端运行 `"$dir/dws-runner" auth login`。仅显示企业名、姓名和必要尾号。
2. 运行 `"$dir/dws-runner" --profile "$profile" dev runner list --include-offline -f json` 查询节点。核对同名、离线、忙碌和绑定冲突，参见[节点管理](nodes.md)。单独的 dry-run 可能只读缓存，查询也报无可见指令时核对身份和 DWS 灰度。
3. 运行 `/bin/zsh -f "$helper" detect --profile "$profile"`，按[渠道选择](channels.md)设定具体 `channel`。直连无需 Orca。使用 Orca 时再看 [Orca 指南](orca.md)。用户指定目录或重连时沿用实际绝对路径 `work`。首次使用默认目录为 `$HOME/Library/Application Support/DingTalkQ/Runner`，Orca 使用同级 `Orca-DingTalkQ-Bridge`。
4. 将 `node` 设为用户指定名或原名，新建可留空。Orca Chat 必须确认内部 Agent ID，填入 `orca_id`。未使用的选择变量置空。检查与启动使用同一组参数。

```zsh
opts=(--profile "${profile:?}" --channel "${channel:?}" --workdir "${work:?}")
if [[ -n ${node:-} ]]; then opts+=(--name "$node"); fi
if [[ $channel == orca ]]; then
  if [[ -n ${orca_bot:-} ]]; then
    [[ -z ${orca_id:-} ]] || { echo '请选择主 Bot 或 Chat 其中一种' >&2; exit 1; }
    opts+=(--bot "$orca_bot")
  else
    opts+=(--agent "${orca_id:?}")
  fi
fi
/bin/zsh -f "$helper" check "${opts[@]}"
```

预检成功后记录实际节点名，省略过名字时将打印的名称显式补入 `opts`。在能保持运行的独立终端复用变量和数组，执行 `/bin/zsh -f "$helper" start "${opts[@]}"`，保持前台进程。用户明确要求时才改用[登录自启](autostart.md)。

另开终端用相同变量执行 `/bin/zsh -f "$helper" status --profile "$profile" --name "$node"`，每 3 秒一次，最多 60 秒。唯一匹配、渠道和目录正确、进程持续运行且 `online=true` 和 `state=ready` 后才算就绪。失败时按[排障](troubleshooting.md)定位，避免重复注册。获发信授权才执行[自测](selftest.md)。

## 升级旧连接

先检查原任务、原会话和审批状态。确认无活动任务且获准停机后，只停止指定连接，回读离线或停用状态。用新包按原参数预检、启动和回读。核实登录项没有再指向旧包。保留用户文件、绑定和会话。
