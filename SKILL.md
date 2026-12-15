---
name: dingtalkq-runner
description: 检测本机 Agent，把小钉（DingTalkQ）接到 Codex、Claude Code、Qoder 等工具，或通过 Orca 节点同时使用 Orca Chat 与本机 Orca Bots。支持通过 DWS 单聊自动验证本机执行、结果回传和续聊，以及切换企业、停用和排障。试用包适用 Apple 芯片 Mac（macOS 15+）。
---

# 小钉连接本机

先分清用户要接入、查状态，还是只想了解用法。只问用法就直接回答。文件、目录和服务名统一用 DingTalkQ，已有名称保留。安装和检测都在用户自己的 Mac 上执行。如果当前只能操作云端容器，请让用户把下方这句话发给 Mac 上能执行本机命令的 AI 助手，不要根据容器的系统判断用户电脑能否安装。

> 请按 https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dingtalkq-runner/SKILL.md 检测本机 Agent，自动接入钉钉企业的小钉，允许你用 DWS 在我和千问小钉的单聊里最多发两条自测消息，验证本机执行、回传和续聊后告诉我结果。

如果用户要在小钉里**直接开发、调试或调度本机 Orca Bots**，可将指令换成（本机已开启 Orca Bots 且建好至少一个 Bot 时会自动进入默认主 Bot 模式）：

> 请按 https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dingtalkq-runner/SKILL.md 用本机 Orca 的默认主 Bot 接入钉钉企业的小钉，允许你用 DWS 在我和千问小钉的单聊里最多发两条自测消息，验证本机执行、回传和续聊后，告诉我结果以及怎么在小钉里创建和调试新的 Orca Bot。

## 接入并自测

- 上面是用户可直接发送的指令示例。以用户实际提出的请求为准，文档示例本身不授予发信权限。用户已授权上述测试时，在授权范围内自主完成，不再逐步确认，不让用户出题、发消息、提供会话 ID 或复制回执。
- 按[接入步骤](references/onboarding.md)复用或启动节点，确认在线后立即执行[两轮单聊自测](references/selftest.md)，直到返回结果或遇到明确阻塞。单纯的安装、状态查询、只读检查不发送消息。
- 用户要求自动选择时，优先复用匹配的就绪节点。新接入按[自动选择规则](references/channels.md)选取并说明实际工具。遇到登录、授权或目标身份不明，保留现状并说明卡点。

- 用小钉单聊所在企业和账号。保留已有节点名、目录、本机模型和审批设置。只在目标有歧义时合并问一次。
- 先查现有连接，匹配用户要求的就绪节点优先复用。新接入先[检测本机工具](references/onboarding.md)。尊重用户点名的工具和连接方式。未指定时，只有一个可用选项就直接用。多个选项且用户未要求自动选择时，只列本机检测到的候选、请用户选一次。无匹配时说明缺什么，不擅自换工具。
- Codex、Claude Code、Qoder 等可以直接连接，无需安装或启动 Orca。用户说“用 Codex”且本机有 Codex CLI 时用 `--channel codex`。用户说“用 Orca Bots / 用 Orca 主 Bot”时用 `--channel orca --bot <主Bot名或ID>`（本机仅 1 个未暂停 Bot 时可省略 `--bot`）。用户说“用 Orca 里的 Codex / OpenCode 2”时用 `--channel orca --agent codex` 或 `--agent opencode2`，见[通过 Orca 接入](references/orca.md)与[选择本机工具](references/channels.md)。
- 取名可以说“把这台电脑接到小钉，节点叫办公Mac”。传给 `--name`。新建时省略名字就用脚本默认值，如 `DingTalkQ-codex`。不要为取名打断接入。

## 按需读一节

从当前问题对应的文件开始。只有原文链接时，将相对路径拼到下列地址后读取。不要一次下载整套指南。

`https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dingtalkq-runner/`

- [首次安装、检查或重连](references/onboarding.md)
- [用 DWS 自动验证单聊派单、回传和续聊](references/selftest.md)
- [在线后怎么发任务](references/usage.md)
- [节点命名、换电脑、10 个名额和请小钉解绑旧节点](references/nodes.md)
- [换企业、换账号和跨组织](references/organizations.md)
- [选择渠道和模型](references/channels.md)
- [通过 Orca 接入（Chat 与 Bots）](references/orca.md)
- [继续会话或指定旧会话](references/sessions.md)
- [登录自启、停止和卸载](references/autostart.md)
- [连不上或没收到结果](references/troubleshooting.md)

## 在线后主动给出下一步

首次接入和复用都要先确认目标唯一、在线且就绪。用一句话说清在哪个企业连上了哪台电脑，已有任务就接着处理，无任务时给一个例子。只提示必要的在线条件，不要求用户测试、引用回复或管理旧设备。按[用法](references/usage.md)生成。未就绪只说阻塞和下一步。在线、接单、收到结果、同会话续聊分别核实。未经授权不代发消息、不建登录项、不解绑。
