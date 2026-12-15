# 管理节点

默认名为 `DingTalkQ-渠道ID`，Orca Chat 按 Agent 命名，如 `Orca-Codex`。用户点名时使用 `--name "$node"`，重连沿用原名。改名可能建立新绑定。核对同名冲突、任务和离线节点，不自动改名或注销。

每个账号跨企业最多 10 个未解绑节点。离线仍占名额。达到上限时先考虑重连。单个企业的列表不能证明全局总数。在原企业查询 `"$dir/dws-runner" --profile "$profile" dev runner list --include-offline -f json`。

仅在用户明确要求解绑指定闲置节点、归属和绑定唯一且已停机无任务时，使用 `"$dir/dws-runner" --profile "$profile" dev runner unbind --binding-id "$binding_id"` 并回读。无法确认时停止，不清理其他设备。
