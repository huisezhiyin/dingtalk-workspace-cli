---
name: dingtalkq-orca
description: 在 Apple 芯片 Mac 上为小钉（DingTalkQ）安装或检查本机 Orca Runner，按用户指定的企业、账号、Agent 和目录接入，验证节点、续聊与停止。适用于首次接入、重连、切换和卸载。
---

# 小钉（DingTalkQ）接入 Orca

用户让你接入时，在用户自己的 Mac 上完成下载、校验、预检、启动和状态回读。**确认在线后，主动告诉用户节点叫什么、去哪发消息、第一句怎么说、如何续聊和停止。** 仅咨询、检查或卸载时按对应范围操作。确有歧义时合并提问，已明确的偏好直接用。

## 节点怎么取名

用户可以在接入时直接说“用 OpenCode 2，节点叫 orca1”。将名字原样传给 `--name`。用户只问怎么取名时，解释用法即可，不要改动连接。

- **没指定名字**时，已有连接沿用原名。新建时按脚本默认值命名。OpenCode 2 对应 `Orca-OpenCode2`，Codex 对应 `Orca-Codex`，OpenCode 对应 `Orca-OpenCode`，其他 Agent 用 `Orca-<Agent ID>`。不用为了取名额外提问。
- **多台电脑或多个 Agent** 可用容易区分的短名，例如 `家里Mac`、`公司Mac` 或 `orca1`、`orca2`。示例名不代表用户选择。
- **已有节点要改名**时，先说明新名字可能生成新绑定，旧会话不会自动迁移。核对原连接和任务后再按用户意愿处理，不自动解绑或覆盖同名节点。

## 接入前

- 产品英文名写 **DingTalkQ**。新建文件、服务和目录沿用这个名称。保留已有目录和服务名称。
- 先看这次请求和现有连接。用户说用 OpenCode 2 就选 `opencode2`。没有指定时沿用 `DWS_ORCA_AGENT` 或该目录的 Orca 默认 Agent。保留本机模型、审批和网络配置，不代改其他 Agent 的配置。指定模型时先核实所选 Chat 的设置，无法确认就说未验证。不要通过读取会话数据库或密钥来确认。
- 任务以本机 Agent 的权限运行。首次用随包的 `Orca-Demo`，它不是安全沙箱。只有用户明确指定时才切到其他目录。已有部署先查使用中的目录和节点，别重复安装或重连。
- 本页适用于 macOS 15+、Apple 芯片、本地 Orca Chat。需要 Orca CLI 和 jq。没有本机执行权限时说明限制，不能声称已连接。

## 1. 准备试用包

使用[个人 Fork 预发布](https://github.com/huisezhiyin/dingtalk-workspace-cli/releases/tag/orca-preview-20261213-df3c777)。无需 Git、Go 或替换系统 DWS。以下命令会打印临时脚本和安装目录，后续调用沿用实际输出的绝对路径。不要把下载内容直接管道给 shell。

```sh
(
  set -eu
  helper="$(mktemp -d)/setup.zsh"
  curl -q -fsSL --proto '=https' --proto-redir '=https' --max-time 45 \
    https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dfc419a720780f6ae977f90c6180c33e1e771a3a/scripts/setup.zsh -o "$helper"
  printf '%s  %s\n' b61c3e7174a0a05de70a7b2dea735799d956c8986e60c355d415bd7ff7e127b2 "$helper" | shasum -a 256 -c -
  printf 'helper=%s\n' "$helper"
  /bin/zsh -f "$helper" prepare
)
```

将上面打印的脚本路径记作 `helper`，最后一行目录记作 `dir`。已安装时复核后复用。脚本校验 ZIP、可执行文件及本地签名。该包未经 Apple 公证，系统拦截或校验失败就停止，不关闭安全保护。仅检查或卸载时跳过安装，用现有目录里的 `dws-runner`。

## 2. 确定连接

1. 用 `"$dir/dws-runner" profile list -f json` 查看有效身份。只向用户展示企业、姓名和必要尾号。用和小钉单聊相同的企业及账号。多个候选且上下文无法区分时请用户选，不按排列顺序、默认企业或最近登录猜测。通过 `--profile` 传入所选条目真实的 `.profile`，全程保持一致。名字唯一也可用 `--org`。钉钉对应“企业AI事业部”，与“阿里巴巴”分开。需要登录时请用户完成 `"$dir/dws-runner" auth login`，再查身份。应用未授权时停在该企业。
2. 确认 Orca 正在运行，缺少 CLI 时引导用户从 Orca 设置安装。工作目录 `work` 默认取 `"$dir/Orca-Demo"`。用 `orca worktree show --environment local --worktree "path:$work" --json` 检查。仅在示例目录尚未加入（`selector_not_found`）时运行 `orca repo add --environment local --path "$work" --kind folder --json` 后复查。其他错误先定位，不重复添加。
3. 用 `orca agent installed --environment local --worktree "path:$work" --json` 核对 Agent ID。按用户指定或唯一默认值选，未安装时不要换成别的 Agent。按照上面的命名规则确定 `node`，不要用示例值覆盖实际选择。

## 3. 先检查再启动

以下为 zsh 写法。将 `helper`、`profile`、`agent`、`node`、`work` 设为上一步的实际值，命令分步执行。在发送到其他终端时保留逐参数引用。

```zsh
opts=(--profile "$profile" --agent "$agent" --name "$node" --workdir "$work")
/bin/zsh -f "$helper" status "${opts[@]}"
/bin/zsh -f "$helper" check "${opts[@]}"
```

- 先查同名节点和本机已有进程。已有相同身份、目录、Agent 的在线连接就复用。无法核实归属、同名冲突或仍有任务时不要启动、停机、解绑或自动改名。检查失败不再往下执行。
- 正常启动时在可保持的独立终端或持久 PTY 执行 `/bin/zsh -f "$helper" start "${opts[@]}"`。该命令会注册并前台接单，保留窗口。无法维持前台进程时说明如何启动，不要谎报在线。
- 仅当用户明确要求登录自启时，用 `login-agent` 替代 `start`。它写入当前用户的 `com.dingtalkq.orca.*.plist` 并尝试加载。记录打印的路径。登录时启动一次，需要 Orca 可用，失败不会反复重启。已有登录项不覆盖，先核对。不要同时启动两种模式。
- 在另一个终端用同一身份和节点名重复查询 `status`，每 3 秒一次，最多 60 秒。仅当目标节点唯一、`online=true` 且 `state=ready` 才报告在线。未就绪时检查终端错误或本次登录项，不循环注册。不要把在线当作任务完成。

## 4. 在线后直接给出用法

首次启动和复用在线节点都要给出下面这样的简短回复。先用本次回读的企业、节点名、实际 Agent 和目录替换例子。**两句都填好真实节点名，用户无需自行替换。** 未就绪时只说明卡在哪一步和下一步怎么做，不给出成功提示。

**节点 orca1 已在线** · OpenCode 2 · 工作目录 `Orca-Demo`

打开 **企业AI事业部** 的小钉（DingTalkQ）单聊，先发这一句。

> 用本机节点「orca1」新开会话，只读取当前目录的 test.txt，逐字回复文件内容，不修改文件。

等收到文件原文后，再发这一句。

> 用本机节点「orca1」继续刚才的会话，把上一条结果倒序输出。找不到就停止，不要新开或改派。

日常使用时，把“读取文件”换成你要做的事即可。请保持 Orca 和连接窗口打开，任务结束后在连接窗口按 Ctrl+C 停止。

### 按实际情况调整回复

- 非示例目录或没有 `test.txt` 时，首句保留节点名和新开会话要求，任务改为“只告诉我当前目录名，不修改文件”。第二句改为将该目录名倒序输出。
- 如果通过登录项启动，告诉用户可让本机 Agent “停止本机节点「orca1」并取消登录自启”，替换为实际名。不要提示用户在窗口按 Ctrl+C。
- 由用户在同企业小钉单聊发送，未经授权不代发。核对小钉的最终回执和 Orca 中同一个 Chat 的两轮结果后才报告任务通过。找不到会话时先核对原节点、目录、Agent 和会话 ID。结果未明时不要重复派发写操作。

## 停止、切换与卸载

先确认没有正在执行的任务。前台连接在对应窗口按 Ctrl+C。登录项只对本次已核实的路径执行 `launchctl bootout "gui/$(id -u)" "$plist"`。再查目标节点离线，确认没有任务。若明确要求取消自启，移除对应的 plist。切换企业重新选择身份，旧绑定 ID 和会话不跨企业复用。

同一账号跨企业最多 10 个未解绑节点，离线也占名额。同一绑定重连不重复计数。达到上限时用 `"$dir/dws-runner" --profile "$profile" dev runner list --include-offline -f json` 核对闲置节点。只按用户明确选择的原企业和绑定 ID 解绑。

卸载时先停止连接，保留用户文件，仅清理本次安装的版本目录及本次登录项。不要删除系统 DWS、登录资料、Orca 项目或会话。
