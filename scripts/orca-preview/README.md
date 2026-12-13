# 用小钉调用本机 Orca

此分支供 macOS 15 及以上的 Apple 芯片 Mac 试用。需要 Git、Go（见仓库 go.mod）、Xcode 命令行工具、jq 和 Orca CLI。请先确认小钉已开通本机能力，并用 DWS 登录同一企业的账号。

## 启动

先在 Orca 打开独立测试目录，用 Codex 或 OpenCode 确认模型可以回复。然后在终端执行以下命令。

```sh
git clone --single-branch --branch feat/runner-orca-preview https://github.com/huisezhiyin/dingtalk-workspace-cli.git dws-orca-preview
cd dws-orca-preview
./scripts/orca-preview/启动小钉.command
```

启动器执行 `make build`，只更新仓库内的 `./dws`，沿用本机登录，不覆盖系统安装。下次可在此目录执行 `git pull --ff-only` 后再打开启动器。只想构建时执行 `make build`。

1. 按序号选择**小钉单聊所在企业和账号**。若目标账号未列出，先在仓库根目录运行 `./dws auth login` 登录。
2. 选择刚才在 Orca 打开的目录，再选一个 Agent。核对窗口里的企业、节点和工作目录并按提示确认。等连接就绪，保留终端和 Orca。小钉派来的任务会以本机权限运行，文件操作请在 Orca 内确认。
3. 在同一企业的小钉单聊说「列出我的在线本机节点」。看到名字后，试下面的话。

## 可以直接复制

- 用本机节点 Orca-Codex 新开会话，只告诉我当前目录名，不修改文件。
- 用本机节点 Orca-OpenCode2 新开会话，列出当前目录的一级文件，不修改文件。
- 继续刚才的本机 Orca 会话，概括上一步的结果。找不到就停止，不要新开或改派。

以启动窗口打印的节点名为准。只想用一个 Agent 时启动一次即可。要同时用两个，再打开一次启动器，选另一个 Agent。每个节点固定对应一个 Agent，模型与审批沿用 Orca 配置。切换 Agent 请点名对应节点新开会话。多任务交错时，优先引用目标回复，或给出准确的 Orca 会话 ID，并说「找不到请停止」。续聊检索仍在验证，遇到找不到记录先核实原会话，不要重复派发有写入的任务。

## 换企业、断线和名额

- 启动器只固定本次连接的企业和账号，不改 DWS 默认企业。换企业请等任务结束，按 Ctrl+C 停止，再选目标企业重新连接。节点和旧会话不会跨企业迁移，原 bindingId 不能带到其他企业。
- 意外断线时选回原企业、账号、目录和 Agent。先检查任务是否已经完成，避免重复操作。正常结束请按 Ctrl+C，等待退出。
- 同一账号跨企业最多 10 个未解绑的 DWS 节点。离线仍占名额，重连同一绑定不重复计数，已停用或吊销不计入。
- 需要清理时，先用 `dws profile list` 找到闲置节点的企业和账号。在仓库根目录执行 `./dws --profile 'corpId:userId' dev runner list --include-offline`，核对归属和任务已结束后，才用 `./dws --profile 'corpId:userId' dev runner unbind --binding-id '节点ID'`。替换引号里的示例值。

## 排查

- 企业未授权和登录过期是两件事。确认所选企业和小钉一致。已登录仍未授权时，请联系接入方检查应用授权。启动器不会改连其他企业。
- 连接成功但小钉没看到节点，先核对两边企业和账号，再查小钉的本机能力是否已开通。启动器不改灰度、技能或模板。
- 如果 Orca 提示模型地区不可用，先在 Orca 选择当地可用的模型，确认能正常对话。启动器不设置代理。
- 仅检查企业、目录和 Agent 时，在仓库根目录运行 `./scripts/orca-preview/启动小钉.command --preview`，不会注册节点。
