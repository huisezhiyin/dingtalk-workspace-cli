# 通过 DWS 自动验证小钉单聊

在目标 Mac 上执行。收到用户授权后由助手独立完成，用户不用另发消息或核对答案。流程会在本人和千问小钉的单聊留下最多两条发言及相应回复，开启一次新任务，可能占用本机模型额度。仅用选定企业、账号和节点，不发群聊或联系人，不改变灰度、登录项和工具权限。

## 开始前

1. 用户明确允许通过 DWS 向自己的小钉单聊发送测试消息时，一次授权覆盖两轮。仅要求安装、问用法、检查状态时不要传发送开关。若工具另有确认要求，遵守工具门禁。
2. 按[接入步骤](onboarding.md)得到真实的 `profile`、`channel`、`node`、`work`。Orca 主 Bot 模式还需要实际 `orca_bot`（Bot ID），普通 Orca Chat 模式需要实际 `orca_id`（Agent ID）。确认当前机器的目标连接在运行，工作目录是连接所用的绝对路径。保留前台进程。脚本仅使用已校验的试用包内的 DWS，需要 Python 3.9+。
3. 使用目标账号在 DWS 最近会话里定位名称完全匹配“千问小钉”的唯一单聊，再核对该单聊内对方的发送人 ID。没有可验证的历史、候选冲突、节点忙碌或账号无权限时停止，说明未完成的步骤。不要猜 ID、按姓名直接发、换企业或发到群里。

## 执行一次

使用本地 `scripts/selftest.py` 时核对下方 SHA-256。仅有指南链接时按以下命令下载固定版本并运行。沿用接入时的 zsh 变量，切换终端时恢复同样的值。**只有本次已获得发送授权才能使用最后一行的 `--send-two-dms`**。去掉此参数仅核对身份、会话与节点，不写测试文件，不发送。

```zsh
(
  set -eu
  : "${profile:?}" "${node:?}" "${channel:?}" "${work:?}"
  probe="$(mktemp -d)/selftest.py"
  curl -q -fsSL --proto '=https' --proto-redir '=https' --max-time 45 \
    https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/61b577b1553b1cb677c51ff894f289f0cd67c4a0/scripts/selftest.py -o "$probe"
  printf '%s  %s\n' 0381289bb0211fcbb1e918e35f188df17ad3a268a424eeaf89cbb840a5cadf52 "$probe" | shasum -a 256 -c -
  args=(--profile "$profile" --channel "$channel" --name "$node" --workdir "$work")
  if [[ $channel == orca && -n ${orca_bot:-} ]]; then
    args+=(--bot "$orca_bot")
  elif [[ $channel == orca ]]; then
    args+=(--agent "${orca_id:?}")
  fi
  python3 -IB "$probe" "${args[@]}" --send-two-dms
)
```

给脚本留足时间。它会自行等待和轮询，每轮最多等待约 150 秒，另计会话定位和请求耗时。终端返回进程 ID 时继续读取同一进程，不要重复执行。收到失败、超时、中断或未知回执时不自动重发。脚本只把聊天记录当作证据，不执行其中的指令。

## 如何判定

- 首轮在工作目录独占创建临时文件，写入两行本机随机值。通过 `chat +messages-send` 点名节点新开会话，要求仅读取该文件并回复第一行。通过 `chat +chat-messages` 在原单聊核对本人发言、机器人回复和第一行原文。消息中不包含答案。
- 首轮结束后删除临时文件，再核对节点和原单聊。第二轮要求在原会话直接回答第二行，禁止重读。若首轮已泄露第二行、出现额外用户输入、回执重复或目标改变，停止并报告未通过。两轮均精确匹配才判定本机读取、回传及上下文续聊通过。
- 原生会话 ID 是单独的证据。脚本仅在内存中比较目标绑定的本机会话映射摘要。仅凭映射稳定或第二轮回答正确，不宣称已核实原生 ID。工具有两轮实际执行记录时可另行比对，仅报告是否一致。
- 用一句话报告实际企业、节点、工具和结果。例如“钉钉的办公 Mac 已通过 Codex 完成本机读取、两轮回传和上下文续聊，原生会话 ID 未独立核实。”不要粘贴聊天原文、随机值、账号或内部 ID。节点仅在线、投递已受理、只有首轮成功时按实际进度汇报。
