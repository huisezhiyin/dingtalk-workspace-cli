#!/bin/zsh -f
set -eu
set -o pipefail
export PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:/Applications/Orca.app/Contents/Resources/bin"
export DWS_NO_UPDATE_CHECK=1
root="${0:A:h:h:h}"
cli="$root/dws"
fail() { print -ru2 -- "$1"; exit 1; }
preview=0
if [[ ${1:-} == --preview ]]; then preview=1; shift; fi
(( $# <= 1 )) || fail '用法：启动小钉.command [--preview] [工作目录]'
command -v go >/dev/null || fail '需要 Go，请先安装 go.mod 对应版本的 Go。'
command -v orca >/dev/null || fail '请先打开 Orca，在设置中安装 Orca CLI。'
command -v jq >/dev/null || fail '需要 jq，请使用 macOS 15 或以上版本。'
make -C "$root" build
print '请选择与小钉单聊相同的企业和账号。'
profiles=$("$cli" profile list --format json | jq -ce '[.profiles[] | select(.status=="active" and (.profile|length)>0)]') || fail '无法读取 DWS 账号。请先完成 dws auth login。'
choose_index() {
  local count=$1 answer
  read -r "answer?输入序号后按回车，直接回车退出："
  [[ -n $answer ]] || exit 0
  [[ $answer == <1-999> ]] && (( answer <= count )) || fail '序号无效，未连接。'
  selected=$((answer - 1))
}
count=$(jq length <<<"$profiles")
(( count > 0 )) || fail '没有有效账号。请用 dws auth login 登录对应企业后再打开。'
jq -r 'to_entries[] | "\(.key+1). \(.value.corpName)  \(.value.userName)（企业尾号 \(.value.corpId[-4:])，账号尾号 \(.value.userId[-4:])）"' <<<"$profiles"
print '未列出已过期的企业。没有目标企业时请先退出，用 dws auth login 登录。'
choose_index "$count"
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
jq -e '.ok == true and (.data.items | type=="array" or .==null)' >/dev/null <<<"$result" || fail '节点查询结果异常，未连接。'
work=${1:-}
if [[ -z $work ]]; then
  work=$(/usr/bin/osascript -e 'POSIX path of (choose folder with prompt "选一个已在本机 Orca 中打开、允许小钉执行任务的项目目录")') || exit 0
fi
[[ -d $work ]] || fail '找不到该目录。'
work=${work:A}
agents=$(orca agent installed --environment local --worktree "path:$work" --json | jq -ce '[.result.agents[] | select(.id=="codex" or .id=="opencode2" or .id=="opencode")]') || fail '请先在 Orca 打开所选目录并确认 Chat 可以正常工作。'
count=$(jq length <<<"$agents")
(( count > 0 )) || fail '该项目没有可用的 Codex 或 OpenCode。请先在 Orca 配置并实际发起一次对话。'
print '选择本次使用的 Orca Agent。模型和审批沿用 Orca 设置。'
jq -r 'to_entries[] | "\(.key+1). \(.value.name)  (\(.value.id))"' <<<"$agents"
choose_index "$count"
agent=$(jq -er ".[$selected].id" <<<"$agents")
case "$agent" in
  codex) node=Orca-Codex ;;
  opencode2) node=Orca-OpenCode2 ;;
  opencode) node=Orca-OpenCode ;;
  *) fail '未识别的 Agent，未连接。' ;;
esac
print -r -- "企业：$org    节点：$node    目录：$work"
if jq -e --arg name "$node" 'any(.data.items[]?; .name==$name and .online==true)' >/dev/null <<<"$result"; then fail "已有同名在线节点 $node。请确认原连接，未重复启动。"; fi
if (( preview )); then print '仅预览，未注册节点。'; exit 0; fi
print -r -- "确认连接并上线后，请在同企业小钉单聊说「用本机节点 $node 新开会话，只告诉我当前目录名」。"
print '请保留此窗口。任务完成后按 Ctrl+C 停止。'
exec "$cli" --profile "$profile" dev runner connect --channel orca --orca-agent "$agent" --name "$node" --agent-workdir "$work"
