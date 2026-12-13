# 节点怎么取名

节点名让小钉知道该找哪台电脑、哪个工具。用户可以直接说“把家里这台 Mac 接到小钉，用 Codex，节点叫家里Mac”。把用户选定的短名作为单独参数传给 `--name "$node"`。不要用示例名覆盖用户选择。

- 新建直连默认叫 DingTalkQ-渠道ID，例如 DingTalkQ-codex。同一台电脑接多个工具时可以叫“办公Mac-代码”和“办公Mac-文档”。多台机器避免重名。
- Orca 沿用 Orca-Codex、Orca-OpenCode、Orca-OpenCode2 或 Orca-内部ID。已有节点优先沿用原名。名称里写了工具名不会自动更改渠道。
- 改名可能产生新绑定，旧会话不会自动迁移。先核对原节点是否有任务，说明影响后按用户选择处理。同名冲突先查所有渠道及离线记录，不自动改名、强占或解绑。
- 用户明确指定 bindingId 时保留该 ID。通用脚本不接收此参数，先在原身份列表核实归属、设备和渠道，按原 DWS 连接参数显式传入 `--binding-id "$binding_id"`。无法核实或冲突就停止，不回退到自动生成。

## 达到上限

同一账号跨企业合计最多 **10 个未解绑的 DWS 节点**，离线仍占名额，同一绑定重连不新增。单个企业的列表无法证明跨企业总数。

收到上限提示时直接告诉用户“你的账号已达到 10 个节点上限。可以重连已有节点，或先解绑一台不用的设备。离线节点也占名额。”

用 `"$dir/dws-runner" --profile "$profile" dev runner list --include-offline -f json` 在用户选定的原企业核对闲置节点。只有用户明确选定并要求解绑、已停机且无任务时，才按对应 bindingId 执行 `"$dir/dws-runner" --profile "$profile" dev runner unbind --binding-id "$binding_id"`，随后回读。不要清理历史记录或他人设备。
