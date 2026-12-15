  if [[ -n ${orca_bot:-} ]]; then
    [[ -z ${orca_id:-} ]] || { echo '请选择主 Bot 或 Chat 其中一种' >&2; exit 1; }
    opts+=(--bot "$orca_bot")
  else
    opts+=(--agent "${orca_id:?}")
  fi
