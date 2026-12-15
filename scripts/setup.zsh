#!/bin/zsh -f
# Portable bootstrap for the official macOS beta. No change to the system dws.
set -euo pipefail
umask 077
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:/Applications/Orca.app/Contents/Resources/bin"
export DWS_NO_UPDATE_CHECK=1
unset ORCA_AGENT_SESSION_ID ORCA_STRUCTURED_SESSION ORCA_AGENT_SESSION_SPAWN_TOKEN ORCA_TERMINAL_HANDLE ORCA_RUN_ID ORCA_DISPATCH_ID ORCA_DISPATCH_CAPABILITY
if [[ -z ${DWS_CONFIG_DIR:-} && ${TMPDIR:-} == /tmp/oacp-* ]]; then
  darwin_tmp=$(/usr/bin/getconf DARWIN_USER_TEMP_DIR 2>/dev/null || true)
  if [[ -n $darwin_tmp && -d $darwin_tmp ]]; then
    export TMPDIR="$darwin_tmp" TMP="$darwin_tmp" TEMP="$darwin_tmp"
  fi
fi
base="$HOME/Library/Application Support/DingTalkQ/Beta"
bundle=DWS-Mac-arm64-v1.0.73-beta.3
release=https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases/download/v1.0.73-beta.3
archive_sha=3f4bcebe377e3e85b20f439b41d0967ace5083a4ab4c9cf1bb075d3a9aa343ac
bin_sha=02fe0a6d79a424e8868085e512ae55817e4d40111a9a1634e849cab3fd12471c
dir="$base/$bundle"
cli="$dir/dws-runner"
fail() { print -ru2 -- "$*"; exit 1; }
verify() {
  [[ -f $1 && ! -L $1 ]] || fail "缺少可信的本地文件 $1"
  [[ $(/usr/bin/shasum -a 256 < "$1") == "$2  -" ]] || fail "文件校验失败，未执行或覆盖 $1"
}
action=${1:-help}
case "$action" in
  prepare|detect|check|start|status|login-agent) shift ;;
  *) fail '用法：setup.zsh prepare | detect | check | start | status | login-agent [--org 企业 | --profile corpId:userId] [--channel 渠道] [--agent Orca内部ID] [--workdir 目录] [--name 节点名]' ;;
esac
org='' selector='' channel='' agent='' node='' work=''
while (( $# )); do
  [[ -n ${2:-} && $2 != --* ]] || fail "缺少参数值 $1"
  case "$1" in
    --org) org=$2 ;;
    --profile) selector=$2 ;;
    --channel) channel=$2 ;;
    --agent) agent=$2 ;;
    --bot) fail '此版仅支持 Orca Chat，不能指定主 Bot。' ;;
    --name) node=$2 ;;
    --workdir) work=$2 ;;
    *) fail "未知参数 $1" ;;
  esac
  shift 2
done
[[ -z $node || ( $node != -* && $node != *[[:cntrl:]]* && $node == *[^[:space:]]* ) ]] || fail '无效的节点名。'
[[ -z $org || -z $selector ]] || fail '请只指定一种身份选择方式。'
[[ $org != 钉钉 ]] || org=企业AI事业部
[[ $(uname -s) == Darwin && $(/usr/sbin/sysctl -n hw.optional.arm64) == 1 && $(sw_vers -productVersion) == <15->(|.*) ]] || fail '需要 Apple 芯片 Mac 和 macOS 15 或更高版本。'
command -v jq >/dev/null || fail '缺少 jq。'
if [[ $action == prepare && ! -e $dir && ! -L $dir ]]; then
  mkdir -p "$base"
  tmp=$(mktemp -d "$base/.download.XXXXXXXX")
  trap 'rm -rf -- "$tmp"' EXIT
  /usr/bin/curl -q -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 15 --max-time 180 \
    "$release/dws-darwin-arm64.tar.gz" -o "$tmp/dws.tar.gz"
  verify "$tmp/dws.tar.gz" "$archive_sha"
  mkdir -p "$tmp/out/$bundle"
  /usr/bin/tar -xOf "$tmp/dws.tar.gz" ./dws > "$tmp/out/$bundle/dws-runner"
  chmod 0700 "$tmp/out/$bundle/dws-runner"
  verify "$tmp/out/$bundle/dws-runner" "$bin_sha"
  /usr/bin/codesign --verify --strict "$tmp/out/$bundle/dws-runner"
  [[ ! -e $dir && ! -L $dir ]] || fail '安装目录已存在，请重新检查。'
  # Only new installations get new default workspaces. Do not rename an open project.
  mkdir -p "${base:h}/Runner" "${base:h}/Orca-DingTalkQ-Bridge"
  mv "$tmp/out/$bundle" "$dir"
fi
[[ -d $dir && ! -L $dir && -x $cli ]] || fail '请先执行 prepare。已有目录不完整时请保留原目录，核对后再处理。'
verify "$cli" "$bin_sha"
/usr/bin/codesign --verify --strict "$cli"
if [[ $action == prepare ]]; then
  if [[ ! -d "$dir/Orca-Demo" ]]; then
    mkdir -p "${base:h}/Runner" "${base:h}/Orca-DingTalkQ-Bridge"
  fi
  mkdir -p "$base"
  saved_helper="$base/setup.zsh"
  if [[ -f $0 && ! -L $0 && ! -L $saved_helper && ${0:A} != ${saved_helper:A} ]]; then
    tmp_helper=$(mktemp "$base/.setup.zsh.XXXXXXXX")
    /bin/cp -- "$0" "$tmp_helper"
    /bin/chmod 0700 "$tmp_helper"
    /bin/mv -f -- "$tmp_helper" "$saved_helper"
  fi
  print -r -- "$dir"
  exit 0
fi
profiles=$("$cli" profile list -f json | jq -ce '[.profiles[] | select(.status=="active" and (.profile|length)>0)]') || fail '无法查询身份，请检查 DWS 登录。'
matches=$(jq -c --arg org "$org" --arg s "$selector" '[.[]|select(($org=="" or .corpName==$org) and ($s=="" or .profile==$s))]' <<<"$profiles")
if [[ $(jq length <<<"$matches") != 1 ]]; then
  if [[ -n $selector && $(jq length <<<"$matches") == 0 ]]; then
    fail '未匹配到有效账号。--profile 请传 dws-runner profile list -f json 中 active 条目的 .profile（corpId:userId）。按企业名选择请改用 --org，例如 --org 钉钉。'
  fi
  [[ $(jq length <<<"$matches") != 0 ]] || fail '未找到匹配的有效账号。请登录小钉所在企业，未切换企业。'
  jq -r '.[]|"\(.corpName // "") / \(.userName // "") · 企业尾号 \((.corpId // "")[-4:]) · 账号尾号 \((.userId // "")[-4:])"' <<<"$matches" >&2
  fail '有多个有效账号。请选择小钉所在的企业和账号。'
fi
selector=$(jq -er '.[0].profile' <<<"$matches")
jq -r '.[0]|"当前企业 \(.corpName // "") · 账号尾号 \((.userId // "")[-4:])"' <<<"$matches"
runner=("$cli" --profile "$selector" dev runner)
runner_query() {
  local response rc=0
  response=$("${runner[@]}" "$@" -f json 2>&1) || rc=$?
  if (( rc != 0 )) || ! jq -e '.ok==true' >/dev/null 2>&1 <<<"$response"; then
    case "$response" in
      *ENTERPRISE_NOT_AUTHORIZED*) fail '该企业未授权 DWS 应用。未切换企业。' ;;
      *gray_not_enabled*|*GRAY_NOT_ENABLED*|*当前账号无可见指令*)
        fail '当前账号无可见指令。请核对单聊企业和账号，并联系内测负责人确认 DWS dev runner 灰度。未连接。' ;;
      *) fail 'DWS 查询失败，请核对登录、网络和权限，未连接。' ;;
    esac
  fi
  print -r -- "$response"
}
if [[ $action == detect ]]; then
  runner_query detect | jq -ce 'select(.ok==true)|.data|{
    detectedChannel: (if .detectedChannel=="opencode" then "" else .detectedChannel end),
    installedChannels: ((.installedChannels // []) - ["opencode"])
  }'
  exit 0
fi
if [[ -n $agent ]]; then
  [[ $channel != auto ]] || channel=orca
  channel=${channel:-orca}
  [[ $channel == orca ]] || fail '--agent 仅用于 Orca 内部的 Agent。'
fi
result=$(runner_query list --include-offline)
items=$(jq -ce 'select(.ok==true) | .data | select(type=="object" and has("items")) | .items | select(type=="array" or .==null) | . // []' <<<"$result") || fail '节点查询结果异常，未连接。'
if [[ $action == status ]]; then
  [[ $channel != auto ]] || channel=''
  jq --arg n "$node" --arg c "$channel" '[.[]|select(.state!="disabled" and .state!="revoked" and ($c=="" or .channel==$c) and ($n=="" or .name==$n))|{name,channel,state,online,activeTasks,workspaceName}]' <<<"$items"
  exit 0
fi
# Auto is opt-in. A configured channel must never fall through to a different
# installed executable. The detected host is a signal, not an install-order rank.
detected=''
if [[ $channel == auto ]]; then
  detected=$(runner_query detect | jq -ce 'select(.ok==true)|.data|select(.items|type=="array")') || fail '无法识别本机工具，未连接。'
  channel=${DWS_AGENT_CHANNEL:-}
  if [[ -z $channel || $channel == auto ]]; then
    channel=$(jq -r '.detectedChannel // ""' <<<"$detected")
    [[ $channel != opencode ]] || channel=''
  fi
  if [[ -z $channel ]]; then
    choices=$(jq -c '[.items[] | select(.installed==true) | .channel | select(test("^(codex|claudecode|codebuddy|pi|qoder|qoderwork|workbuddy|orca)$"))] | unique' <<<"$detected")
    channel=$(jq -er 'select(length==1)|.[0]' <<<"$choices") || fail "无法唯一确定本机工具。可用渠道 $(jq -r 'join("、")' <<<"$choices")。请选择要用的工具。"
  fi
fi
if [[ -z $work ]]; then
  work="${base:h}/Runner"
  [[ $channel != orca ]] || work="${base:h}/Orca-DingTalkQ-Bridge"
  # Reuse legacy installations without moving a project or its chats.
  if [[ ! -d $work && -d "$dir/Orca-Demo" ]]; then work="$dir/Orca-Demo"; fi
fi
[[ -d $work ]] || fail '工作目录不存在，请用 --workdir 指定。'
work_abs=${work:a}
work=${work:A}
[[ -z ${DWS_AGENT_CMD:-} ]] || fail '指定渠道不能与自定义命令混用，请核对 DWS_AGENT_CMD。'
extra=()
case "$channel" in
  orca)
    [[ -z ${DWS_ORCA_TERMINAL:-}${DWS_AGENT_PERMISSION_MODE:-}${DWS_AGENT_APPROVAL_MODE:-} ]] ||
      fail 'Orca Chat 的执行权限与收件终端由本机 Orca 自动管理，请取消 DWS_ORCA_TERMINAL 和 DWS 权限覆盖。'
    command -v orca >/dev/null || fail '请从 Orca 设置安装 CLI。'
    [[ -z ${DWS_ORCA_BOT:-} ]] || fail '官方 Beta 仅支持 Orca Chat，请取消 DWS_ORCA_BOT 后重试。'
    agent=${agent:-${DWS_ORCA_AGENT:-}}
    if orca worktree show --environment local --worktree "path:$work_abs" --json | jq -e '.ok==true' >/dev/null; then
      work=$work_abs
    elif [[ $work != $work_abs ]] && orca worktree show --environment local --worktree "path:$work" --json | jq -e '.ok==true' >/dev/null; then
      :
    else
      fail '请确认 Orca 已启动并打开所选目录。'
    fi
    agents=$(orca agent installed --environment local --worktree "path:$work" --json | jq -ce 'select(.ok==true)|.result.agents|select(type=="array")') || fail '读取 Orca Agent 失败。'
    if [[ -z $agent ]]; then
      agent=$(jq -er 'if length==1 then . else [.[]|select(.default==true)] end|select(length==1)|.[0].id' <<<"$agents") || fail '请在 Orca 里选择要使用的工具。'
    fi
    [[ $agent =~ '^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$' ]] && jq -e --arg a "$agent" 'any(.[];.id==$a)' <<<"$agents" >/dev/null || fail '所选 Agent 不可用，未改派。'
    if [[ -z $node ]]; then
      case "$agent" in
        codex) node=Orca-Codex ;;
        opencode2) node=Orca-OpenCode2 ;;
        opencode) node=Orca-OpenCode ;;
        *) node="Orca-$agent" ;;
      esac
    fi
    extra=(--orca-agent "$agent")
    executable=${commands[orca]}
    display="Orca / $agent"
    [[ $agent != opencode2 ]] || display='Orca / OpenCode 2 (opencode2)'
    ;;
  opencode)
    fail '请通过 Orca 使用 OpenCode（--channel orca --agent opencode2），不提供直连 OpenCode 通道。'
    ;;
  claudecode|codebuddy|codex|pi|qoder|qoderwork|workbuddy)
    if [[ -z $detected ]]; then
      detected=$(runner_query detect | jq -ce 'select(.ok==true)|.data') || fail '无法检测本机工具。'
    fi
    executable=$(jq -er --arg c "$channel" \
      '.items[]|select(.channel==$c and .installed==true)|.path|select(type=="string" and length>0)' <<<"$detected") ||
      fail "未检测到可用的 $channel，未改派。"
    [[ $executable == /* && -x $executable ]] || fail "无法执行 $channel，请核对本机安装。"
    node=${node:-DingTalkQ-$channel}
    display=$channel
    ;;
  '') fail '使用 --channel auto 自动选择，或直接指定本机工具。' ;;
  *) fail '此助手不支持该渠道，请核对渠道指南。' ;;
esac
print -r -- "$node  ·  $display"
print -r -- "工作目录  $work"
if jq -e --arg n "$node" 'any(.[]; .name==$n and (.online==true or (.activeTasks//0)>0))' <<<"$items" >/dev/null; then
  fail '同名节点在线或有任务，未重复启动。请先核对原连接。'
fi
if jq -e --arg n "$node" --arg c "$channel" '[.[]|select(.name==$n and .state!="disabled" and .state!="revoked")]|length>1 or any(.[];.channel!=$c)' <<<"$items" >/dev/null; then
  fail '同名节点不唯一或渠道不同，未连接。可对原企业的小钉说“看看我的本机节点”，确认后再指定要解绑的闲置节点。'
fi
args=("${runner[@]}" connect --channel "$channel" "${extra[@]}" --name "$node" --agent-workdir "$work")
case "$action" in
  check)
    print -r -- "预检通过，尚未连接。" ;;
  start) exec "${args[@]}" --yes ;;
  login-agent)
    # Only on explicit request. Store arguments as data; never interpolate them into shell code.
    [[ -z ${DWS_CONFIG_DIR:-} ]] || fail '自定义 DWS 配置目录请使用前台连接。'
    id=$(printf '%s\0%s' "$selector" "$node" | shasum -a 256 | cut -c1-16)
    label="com.dingtalkq.$channel.$id"
    plist="$HOME/Library/LaunchAgents/$label.plist"
    domain="gui/$(id -u)"
    print -r -- "$plist"
    [[ ! -e $plist && ! -L $plist ]] || fail '登录项已存在，未覆盖。'
    mkdir -p "$HOME/Library/LaunchAgents"
    service_path="${executable:h}:/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin"
    payload=$(jq -cn --arg label "$label" --arg path "$service_path" --args \
      '{Label:$label,ProgramArguments:$ARGS.positional,RunAtLoad:true,EnvironmentVariables:{PATH:$path,DWS_NO_UPDATE_CHECK:"1"}}' \
      -- "${args[@]}" --yes)
    xml=$(print -r -- "$payload" | /usr/bin/plutil -convert xml1 -o - -- -)
    (set -C; print -r -- "$xml" > "$plist")
    /usr/bin/plutil -lint "$plist"
    launchctl bootstrap "$domain" "$plist" || fail '加载失败，请先核对本次登录项。未重试。'
    ;;
esac
