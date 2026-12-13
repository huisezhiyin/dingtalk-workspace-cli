# 用小钉调用本机 Orca

此分支供 macOS 15 及以上的 Apple 芯片 Mac 试用。需要 Git、Go（见仓库 go.mod）、Xcode 命令行工具、jq 和 Orca CLI。请先确认小钉已开通本机能力，并用 DWS 登录同一企业的账号。

## 启动

先启动 Orca。启动器可自动打开专用的空工作目录或仅含原版示例的目录。使用自己的项目时，先在 Orca 中打开它。预览不会添加目录。

```sh
git clone --single-branch --branch feat/runner-orca-preview https://github.com/huisezhiyin/dingtalk-workspace-cli.git dws-orca-preview
cd dws-orca-preview
./scripts/orca-preview/启动小钉.command
```

启动器执行 `make build`，只更新仓库内的 `./dws`，沿用本机登录，不覆盖系统安装。下次可在此目录执行 `git pull --ff-only` 后再打开启动器。只想构建时执行 `make build`。

只有一个有效账号时直接使用。多账号时选择小钉单聊所在企业和账号。默认工作区优先使用本机 DingTalkQ 的 Orca-DingTalkQ-Bridge，其次是包内同名目录，找不到才打开目录选择器。保留 Orca 的默认 Agent、模型和审批。没有唯一默认值时才选择 Agent。

也可以直接指定企业、节点名、Agent 和已在 Orca 打开的目录。加 `--preview` 只预览，不注册。

```sh
./scripts/orca-preview/启动小钉.command --preview --org 钉钉 --name orca1 --agent opencode2 "$PWD"
```

核对企业、节点和工作目录，按提示确认连接。任务以本机权限运行。显示已连接后保留终端和 Orca。

## 直接交给小钉

在同一企业的小钉单聊里说“orca1 帮我看看当前目录有哪些文件”，把 orca1 换成你的电脑名。接着可以问“有哪些文档？”。要另开会话再说“新开一个，帮我……”。旧版小钉如果无法直接续聊，可以引用原回复说“继续刚才的会话”。

一个节点对应一个 Agent。要同时用两个 Agent，分别连接并取不同的名字。按实际节点名派单，已有任务先确认结果再重试。

## 换企业、断线和名额

- 启动器只固定本次连接的企业和账号，不改 DWS 默认企业。换企业请等任务结束，按 Ctrl+C 停止，再选目标企业重新连接。节点和旧会话不会跨企业迁移，原 bindingId 不能带到其他企业。
- 意外断线时选回原企业、账号、目录和 Agent。先检查任务是否已经完成，避免重复操作。正常结束请按 Ctrl+C，等待退出。
- 同一账号跨企业最多 10 个未解绑的 DWS 节点。离线仍占名额，重连同一绑定不重复计数，已停用或吊销不计入。
- 支持节点管理的小钉可以直接处理旧绑定。在原企业说“看看我的本机节点”，确认旧节点已停止且没有任务，再说“解绑节点「旧电脑」”。等小钉核实结果。解绑保留 ID 的归属和历史记录。
- 想查进度就问“刚才的本机任务跑完了吗？”。等授权时到 Orca 原会话处理。无法恢复旧 Chat 时，核对原目录和 Agent，确实要另开再说“新开会话”。
- 需要清理时，先用 `dws profile list` 找到闲置节点的企业和账号。在仓库根目录执行 `./dws --profile 'corpId:userId' dev runner list --include-offline`，核对归属和任务已结束后，才用 `./dws --profile 'corpId:userId' dev runner unbind --binding-id '节点ID'`。替换引号里的示例值。

## 排查

- 企业未授权和登录过期是两件事。确认所选企业和小钉一致。已登录仍未授权时，请联系接入方检查应用授权。启动器不会改连其他企业。
- 连接成功但小钉没看到节点，先核对两边企业和账号，再查小钉的本机能力是否已开通。启动器不改灰度、技能或模板。
- 如果 Orca 提示模型地区不可用，先在 Orca 选择当地可用的模型，确认能正常对话。启动器不设置代理。
- 仅检查企业、目录和 Agent 时，在仓库根目录运行 `./scripts/orca-preview/启动小钉.command --preview`，不会注册节点。
