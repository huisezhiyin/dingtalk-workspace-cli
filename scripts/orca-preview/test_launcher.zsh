#!/bin/zsh -f
# Run the source or packaged launcher offline, with disposable CLI fixtures.
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export HOME="$tmp/test home" PATH="$tmp:/usr/bin:/bin:/opt/homebrew/bin:/usr/local/bin"
unset DWS_ORCA_AGENT
mkdir -p "$HOME" "$tmp/scripts/orca-preview" "$tmp/Orca-DingTalkQ-Bridge"
launcher="$tmp/scripts/orca-preview/启动小钉.command"
if (( $# )); then
  launcher="$tmp/启动小钉.command"
  cp "$1" "$launcher"
else
  cp "${0:A:h}/启动小钉.command" "$launcher"
fi
printf '#!/bin/sh\nexit 0\n' > "$tmp/make"
cp "$tmp/make" "$tmp/go"
cat > "$tmp/dws" <<'SH'
#!/bin/sh
case "$1" in
  profile) echo "$PROFILES";;
  --profile) case "$5" in
    list) echo "{\"ok\":true,\"data\":{\"items\":$ITEMS}}";;
    connect) printf '%s\n' "$@" > "$HOME/args";;
    *) exit 2;;
  esac;;
  *) exit 3;;
esac
SH
cp "$tmp/dws" "$tmp/dws-runner"
cat > "$tmp/orca" <<'SH'
#!/bin/sh
case "$1 $2" in
  "agent installed")
    if [ -n "${ONLY_WORKTREE:-}" ]; then
      matched=0
      for arg in "$@"; do
        if [ "$arg" = "path:$ONLY_WORKTREE" ]; then matched=1; fi
      done
      if [ "$matched" -eq 0 ]; then
        echo '{"ok":false,"error":{"code":"selector_not_found"}}'; exit 1
      fi
    fi
    if [ -n "$MISSING" ] && [ ! -e "$HOME/added" ]; then
      echo '{"ok":false,"error":{"code":"selector_not_found"}}'; exit 1
    fi
    echo "{\"ok\":true,\"result\":{\"agents\":$AGENTS}}";;
  "repo add") printf '%s\n' "$@" > "$HOME/added"; echo '{"ok":true}';;
  *) exit 41;;
esac
SH
chmod +x "$tmp"/{make,go,dws,dws-runner,orca}
a='{"status":"active","profile":"a:u","corpName":"企业AI事业部","corpId":"aaaa","userId":"uuuu"}'
b='{"status":"active","profile":"b:u","corpName":"乙","corpId":"bbbb","userId":"uuuu"}'
export PROFILES="{\"profiles\":[$a]}" ITEMS='[]' AGENTS='[{"id":"codex"},{"id":"opencode2","default":true}]'
run_preview() { /bin/zsh -f "$launcher" "$@" > "$tmp/out" 2>&1; }
run_preview --preview </dev/null
grep -q Orca-OpenCode2 "$tmp/out"
grep -q 'Orca / OpenCode 2' "$tmp/out"
AGENTS='[{"id":"other"},{"id":"codex"}]' run_preview --preview </dev/null
grep -q Orca-Codex "$tmp/out"
[[ ! -e "$HOME/args" ]]
export MISSING=yes
if run_preview --preview </dev/null; then exit 1; fi
if run_preview "$tmp/Orca-DingTalkQ-Bridge" </dev/null; then exit 1; fi
touch "$tmp/Orca-DingTalkQ-Bridge/.existing"
if run_preview </dev/null; then exit 1; fi
[[ ! -e "$HOME/added" && ! -e "$HOME/args" ]]
rm "$tmp/Orca-DingTalkQ-Bridge/.existing"
for mode in empty sample; do
  if [[ $mode == sample ]]; then print DingTalkQ > "$tmp/Orca-DingTalkQ-Bridge/test.txt"; fi
  run_preview </dev/null
  grep -qx 'folder' "$HOME/added"
  grep -qx 'local' "$HOME/added"
  grep -Fqx "${tmp:A}/Orca-DingTalkQ-Bridge" "$HOME/added"
  [[ -e "$HOME/args" ]]
  rm "$HOME/args" "$HOME/added"
done
unset MISSING
export PROFILES="{\"profiles\":[$a,$b]}"
run_preview --org 钉钉 --agent codex --name 办公Mac </dev/null
grep -qx 'a:u' "$HOME/args"
grep -qx '办公Mac' "$HOME/args"
grep -qx codex "$HOME/args"
rm "$HOME/args"
run_preview --preview <<<2
grep -q '乙' "$tmp/out"
if run_preview --org 钉钉 --agent missing </dev/null; then exit 1; fi
export ITEMS='[{"name":"Orca-OpenCode2","channel":"orca","online":false,"activeTasks":1}]'
if run_preview --org 钉钉 </dev/null; then exit 1; fi
grep -q 未重复启动 "$tmp/out"
grep -q 看看我的本机节点 "$tmp/out"
[[ ! -e "$HOME/args" ]]
export ITEMS='[{"name":"Orca-OpenCode2","channel":"codex","state":"disabled","online":false,"activeTasks":0},{"name":"Orca-OpenCode2","channel":"codex","state":"revoked","online":false,"activeTasks":0}]'
run_preview --org 钉钉 </dev/null
grep -qx 'Orca-OpenCode2' "$HOME/args"
rm "$HOME/args"
mkdir -p "$tmp/real-proj"
ln -s "$tmp/real-proj" "$tmp/link-proj"
ONLY_WORKTREE="${tmp}/link-proj" run_preview --org 钉钉 "$tmp/link-proj" </dev/null
grep -Fqx "${tmp}/link-proj" "$HOME/args"
rm "$HOME/args"
ONLY_WORKTREE="${tmp:A}/real-proj" run_preview --org 钉钉 "$tmp/link-proj" </dev/null
grep -Fqx "${tmp:A}/real-proj" "$HOME/args"
rm "$HOME/args"
print '启动器离线验证通过'
