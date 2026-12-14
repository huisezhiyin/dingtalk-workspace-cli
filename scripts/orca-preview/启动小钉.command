#!/bin/zsh -f
set -eu
set -o pipefail
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:/Applications/Orca.app/Contents/Resources/bin"
export DWS_NO_UPDATE_CHECK=1
root="${0:A:h:h:h}"
cli="$root/dws"
fail() { print -ru2 -- "$1"; exit 1; }
preview=0
chosen='' agent='' org='' work=''
while (( $# )); do
  case "$1" in
    --preview) preview=1 ;;
    --org|--agent|--name)
      [[ -n ${2:-} && $2 != -* ]] || fail "请补充 $1 的值。"
      case "$1" in
        --org) org=$2 ;;
        --agent) agent=$2 ;;
        --name) chosen=$2 ;;
      esac
      shift ;;
    -*) fail "未知参数 $1" ;;
    *) [[ -z $work ]] || fail '只需指定一个工作目录。'; work=$1 ;;
  esac
  shift
done
[[ $org != 钉钉 ]] || org=企业AI事业部
command -v go >/dev/null || fail '需要 Go，请先安装 go.mod 对应版本的 Go。'
command -v orca >/dev/null || fail '请先打开 Orca，在设置中安装 Orca CLI。'
command -v jq >/dev/null || fail '需要 jq，请使用 macOS 15 或以上版本。'
make -C "$root" build
profiles=$("$cli" profile list --format json | jq -ce --arg org "$org" '[.profiles[] | select(($org=="" or .corpName==$org) and .status=="active" and (.profile|length)>0)]') || fail '无法读取 DWS 账号。请先完成 dws auth login。'
choose_index() {
  local count=$1 answer
  read -r "answer?输入序号后按回车，直接回车退出："
  [[ -n $answer ]] || exit 0
  [[ $answer == <1-999> ]] && (( answer <= count )) || fail '序号无效，未连接。'
  selected=$((answer - 1))
}
count=$(jq length <<<"$profiles")
(( count > 0 )) || fail '没有有效账号。请用 dws auth login 登录对应企业后再打开。'
selected=0
if (( count > 1 )); then
  print '你在哪个企业和账号里使用小钉？'
  jq -r 'to_entries[] | "\(.key+1). \(.value.corpName // "")  \(.value.userName // "")（企业尾号 \((.value.corpId // "")[-4:])，账号尾号 \((.value.userId // "")[-4:])）"' <<<"$profiles"
  print '未列出已过期的企业。没有目标企业时请先退出，用 dws auth login 登录。'
  choose_index "$count"
fi
profile=$(jq -er ".[$selected].profile" <<<"$profiles")
org=$(jq -er ".[$selected].corpName" <<<"$profiles")
print -r -- "正在检查 $org 的节点访问权限…"
if ! result=$("$cli" --profile "$profile" dev runner list --include-offline -f json 2>&1); then
  case "$result" in
    *ENTERPRISE_NOT_AUTHORIZED*) fail "$org 未授权当前 DWS 应用访问 Runner。请确认小钉所在企业和应用授权。未切换企业，未连接。" ;;
    *gray_not_enabled*|*GRAY_NOT_ENABLED*) fail "$org 的当前账号尚未开通 Runner。未连接。" ;;
    *) fail "$org 节点查询失败。请检查登录、网络和 Runner 权限。未连接。" ;;
  esac
fi
jq -e '.ok == true and (.data|has("items")) and (.data.items | type=="array" or .==null)' >/dev/null <<<"$result" || fail '节点查询结果异常，未连接。'
default_bridge=0
if [[ -z $work ]]; then
  bridge="$HOME/Library/Application Support/DingTalkQ/Orca-DingTalkQ-Bridge"
  if [[ -d $bridge && ! -L $bridge ]]; then
    work=$bridge
    default_bridge=1
  elif [[ -d "$root/Orca-DingTalkQ-Bridge" && ! -L "$root/Orca-DingTalkQ-Bridge" ]]; then
    work="$root/Orca-DingTalkQ-Bridge"
    default_bridge=1
  elif [[ -d "$root/Orca-Demo" && ! -L "$root/Orca-Demo" ]]; then
    work="$root/Orca-Demo"
  fi
fi
if [[ -z $work ]]; then
  work=$(/usr/bin/osascript -e 'POSIX path of (choose folder with prompt "选一个已在本机 Orca 中打开、允许小钉执行任务的项目目录")') || exit 0
fi
[[ -d $work ]] || fail '找不到该目录。'
work_abs=${work:a}
work_real=${work:A}
work=$work_abs
# Only the empty dedicated folder or this package's pristine sample can
# be added automatically. Never register arbitrary projects during preview.
read_orca_agents() {
  orca agent installed --environment local --worktree "path:$1" --json
}
if response=$(read_orca_agents "$work_abs"); then
  work=$work_abs
elif [[ $work_real != $work_abs ]] && response=$(read_orca_agents "$work_real"); then
  work=$work_real
else
  work=$work_real
  (( default_bridge && !preview )) && jq -e '.ok==false and .error.code=="selector_not_found"' <<<"$response" >/dev/null ||
    fail "请确认 Orca 已运行并打开 $work_abs。"
  contents=("$work"/*(DN))
  if (( ${#contents} )); then
    [[ ${#contents} == 1 && $contents[1] == "$work/test.txt" && -f "$work/test.txt" && ! -L "$work/test.txt" ]] &&
      print -r -- DingTalkQ | cmp -s - "$work/test.txt" || fail "目录里已有文件，请先在 Orca 打开 $work。"
  fi
  orca repo add --environment local --path "$work" --kind folder --json | jq -e '.ok==true' >/dev/null ||
    fail '未能确认 Orca 已打开小钉工作目录，请在 Orca 里核对。'
  response=$(read_orca_agents "$work") || fail '未能读取工作目录中的工具，请检查 Orca。'
fi
agents=$(jq -ce 'select(.ok==true)|.result.agents|select(type=="array")' <<<"$response") || fail "请在 Orca 打开 $work 后重试。"
agent=${agent:-${DWS_ORCA_AGENT:-}}
if [[ -z $agent ]]; then
  agent=$(jq -r 'if length==1 then .[0].id else [.[]|select(.default==true)]|if length==1 then .[0].id else "" end end' <<<"$agents")
fi
agents=$(jq -c '[.[] | select(.id=="codex" or .id=="opencode2" or .id=="opencode")]' <<<"$agents")
count=$(jq length <<<"$agents")
(( count > 0 )) || fail '请先在 Orca 配置 Codex 或 OpenCode。'
if [[ -z $agent ]]; then
  selected=0
  if (( count > 1 )); then
    print '这个项目没有唯一默认 Agent，想用哪个？'
    jq -r 'to_entries[] | "\(.key+1). \(.value.name)  (\(.value.id))"' <<<"$agents"
    choose_index "$count"
  fi
  agent=$(jq -er ".[$selected].id" <<<"$agents")
fi
jq -e --arg a "$agent" 'any(.[];.id==$a)' <<<"$agents" >/dev/null || fail "试用包无法在此项目使用 $agent。未切换 Agent。"
case "$agent" in
  codex) node=Orca-Codex ;;
  opencode2) node=Orca-OpenCode2 ;;
  opencode) node=Orca-OpenCode ;;
  *) fail '未识别的 Agent，未连接。' ;;
esac
node=${chosen:-$node}
[[ $node != -* && $node != *[[:cntrl:]]* && $node == *[^[:space:]]* ]] || fail '请输入有效的节点名。'
display=$agent
[[ $agent != opencode2 ]] || display='OpenCode 2'
print -r -- "$node  ·  $org  ·  Orca / $display"
print -r -- "工作目录  $work"
if jq -e --arg n "$node" 'any(.data.items[]?; .name==$n and (.online==true or (.activeTasks//0)>0)) or ([.data.items[]? | select(.name==$n and .state!="disabled" and .state!="revoked")] | length>1 or any(.[];.channel!="orca"))' >/dev/null <<<"$result"; then
  fail "「$node」已在使用或有同名冲突，未重复启动。请对 $org 的小钉说“看看我的本机节点”，核对原连接。"
fi
if (( preview )); then print '仅预览，未注册节点。'; exit 0; fi
print '任务以本机权限运行。保留此窗口和 Orca，任务结束后按 Ctrl+C 停止。'
exec "$cli" --profile "$profile" dev runner connect --channel orca --orca-agent "$agent" --name "$node" --agent-workdir "$work"
