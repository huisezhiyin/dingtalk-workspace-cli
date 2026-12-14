---
name: dingtalkq-runner
description: 帮用户把小钉（DingTalkQ）接到本机 Agent，或指导使用、命名、切换企业、续聊、停用和排障。主力支持 Orca Chat（含 OpenCode 2 / Codex），也支持 Codex、Claude Code、Qoder 等直连。试用包适用 Apple 芯片 Mac。
---

# 小钉连接本机

先分清用户要接入、查状态，还是只想了解用法。只问用法就直接回答。文件、目录和服务名统一用 DingTalkQ，已有名称保留。接入时在用户自己的 Mac 上执行，先看现有连接。没有本机执行能力时明确说明。

- 用小钉单聊所在企业和账号。保留已有节点名、目录、本机模型和审批设置。只在目标有歧义时合并问一次。
- 已有节点优先按原渠道复用。新接入推荐 Orca Chat，OpenCode 2 用 `--channel orca --agent opencode2`，Codex 用 `--channel orca --agent codex`。不直连 OpenCode。用户明确要求其他受支持的直连方式时按渠道指南执行，目标不明确时先问，不可用时不改派。
- 取名可以说“把这台电脑接到小钉，节点叫办公Mac”。传给 `--name`。新建时省略名字就用脚本默认值，如 `DingTalkQ-codex`。不要为取名打断接入。

## 按需读一节

从当前问题对应的文件开始。只有原文链接时，将相对路径拼到下列地址后读取。不要一次下载整套指南。

`https://raw.githubusercontent.com/huisezhiyin/dingtalk-workspace-cli/dingtalkq-runner/`

- [首次安装、检查或重连](references/onboarding.md)
- [在线后怎么发任务](references/usage.md)
- [节点命名、换电脑、10 个名额和请小钉解绑旧节点](references/nodes.md)
- [换企业、换账号和跨组织](references/organizations.md)
- [选择渠道和模型](references/channels.md)
- [通过 Orca Chat 接入](references/orca.md)
- [继续会话或指定旧会话](references/sessions.md)
- [登录自启、停止和卸载](references/autostart.md)
- [连不上或没收到结果](references/troubleshooting.md)

## 在线后主动给出下一步

首次接入和复用都要先确认目标唯一、在线且就绪。用一句话说清在哪个企业连上了哪台电脑，已有任务就接着处理，无任务时给一个例子。只提示必要的在线条件，不要求用户测试、引用回复或管理旧设备。按[用法](references/usage.md)生成。未就绪只说阻塞和下一步。在线、接单、收到结果、同会话续聊分别核实。未经授权不代发消息、不建登录项、不解绑。
