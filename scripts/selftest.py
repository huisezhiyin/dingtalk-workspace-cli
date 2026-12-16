"""DingTalkQ two-turn self-check. No chat writes unless explicitly authorized."""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
import time
import uuid

ROOT = Path.home() / "Library/Application Support/DingTalkQ"
def _host_arch():
    try:
        if subprocess.run(["/usr/sbin/sysctl", "-n", "hw.optional.arm64"],
                          capture_output=True, text=True).stdout.strip() == "1":
            return "arm64"
    except OSError:
        pass
    return "amd64" if os.uname().machine == "x86_64" else "arm64"


ARCH = _host_arch()
CLI = ROOT / f"Release/DWS-Mac-{ARCH}-v1.0.73/dws-runner"
DIGEST = "9723abce893360ce4fa99a6f9146b3501f351f25cf4fae303ac1721b54737f7a" if ARCH == "amd64" else "2985691cd0dff8fc5778552e2a1b61517bece3dfb3720786836f4f01bd93ad02"
BOT = "千问小钉"
CHANNELS = ("codex", "claudecode", "qoder", "qoderwork", "codebuddy", "workbuddy", "pi", "orca")


class Stop(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Stop(reason)


def call(*args, timeout=30):
    try:
        proc = subprocess.run([str(CLI), *args, "-f", "json"], capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=timeout,
                              env=dict(os.environ, DWS_NO_UPDATE_CHECK="1"))
        result = json.loads(proc.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        raise Stop("DWS 请求失败或结果未知")
    require(proc.returncode == 0 and isinstance(result, dict) and not result.get("error")
            and result.get("ok") is not False, "DWS 返回失败，请核对当前身份、登录和权限")
    return result


def check_cli(profile):
    require(CLI.is_file() and not CLI.is_symlink()
            and hashlib.sha256(CLI.read_bytes()).hexdigest() == DIGEST, "请先用指南校验官方正式包")
    require(subprocess.run(["/usr/bin/codesign", "--verify", "--strict", str(CLI)],
                           capture_output=True).returncode == 0, "DWS 签名校验失败")
    matches = [p for p in call("profile", "list")["profiles"]
               if p["status"] == "active" and p["profile"] == profile]
    require(len(matches) == 1 and ":" in profile, "请使用同一企业当前有效的完整 profile")


def find_chat(run):
    # Use complete windows only. Busy accounts may exceed a single page budget.
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    for hours in (1, 24, 168):
        start = now - datetime.timedelta(hours=hours)
        d = run("chat", "+recent-conversations", "--start", start.isoformat(),
                "--end", now.isoformat(), "--limit", "100", "--page-limit", "24",
                "--total-timeout", "55", timeout=65)["data"]
        require(d["complete"] is True, "会话列表不完整，未选择收件人")
        candidates = [c["conversationId"] for c in d["conversations"]
                      if c["type"] == "direct" and c["nameKnown"] and c["name"] == BOT]
        if candidates:
            require(len(candidates) == 1 and candidates[0], "小钉单聊不唯一")
            return candidates[0]
    raise Stop("近七天无可核验的千问小钉单聊，未发送")


def history(run, cid):
    d = run("chat", "+chat-messages", "--group", cid, "--limit", "50",
            "--order", "desc", "--no-reactions")
    rows = d["messages"]
    require(rows and not d.get("failedCount") and not d.get("failures")
            and all(x["conversationId"] == cid and x["messageId"] and x["senderId"]
                    for x in rows), "原单聊记录不可核验")
    return list(reversed(rows))


def participants(rows):
    peers = {x["senderId"] for x in rows if x.get("sender") == BOT}
    others = {x["senderId"] for x in rows} - peers
    require(len(peers) == 1 and len(others) <= 1, "未找到唯一的千问小钉单聊记录")
    return peers.pop(), others.pop() if others else None


def target(run, args):
    data = run("dev", "runner", "list", "--include-offline")["data"]
    rows = [x for x in data["items"] or [] if x["name"] == args.name
            and x["state"] not in ("disabled", "revoked")]
    require(len(rows) == 1, "目标节点缺失或重名")
    x = rows[0]
    require(x["bindingId"] and x["online"] is True and x["state"] == "ready"
            and x["channel"] == args.channel and x["activeTasks"] == 0
            and x["workspaceName"] == args.workdir.name[:128], "节点未就绪、正忙或目录与渠道不符")
    return x["bindingId"]


def session_map(args, bid):
    # Only compare hashed IDs from the specific binding's local session index.
    scope = args.profile + "\0" + bid
    if args.channel == "orca":
        scope += "\0" + str(args.workdir) + "\0" + args.agent
        if getattr(args, "bot", ""):
            scope += "\0bot\0" + args.bot
    key = hashlib.sha256(scope.encode()).hexdigest()[:32]
    if args.channel == "orca" and getattr(args, "bot", ""):
        name = "orca-bot-sessions.json"
    else:
        name = {"orca": "orca-sessions.json", "codex": "codex-threads.json"}.get(args.channel, "sessions.json")
    folder = Path(os.environ.get("DWS_CONFIG_DIR") or Path.home() / ".dws") / "connect"
    path = folder / ("runner-" + key) / name
    try:
        if path.is_symlink() or path.resolve().parent.parent != folder.resolve() or path.stat().st_size > 2000000:
            return {}
        data = json.loads(path.read_bytes())
        return {hashlib.sha256(k.encode()).digest(): hashlib.sha256(v.encode()).digest()
                for k, v in data.items() if isinstance(v, str) and v}
    except (ValueError, AttributeError, OSError):
        return {}


def since(rows, marker):
    indices = [i for i, x in enumerate(rows) if x["messageId"] == marker]
    require(len(indices) == 1, "消息窗口发生变化，无法核对顺序")
    return rows[indices[0] + 1:]


def ask(run, cid, peer, owner, marker, text, answer, hidden=None):
    require(not since(history(run, cid), marker), "单聊有新消息，已停止")
    sid = str(uuid.uuid4())
    result = run("chat", "+messages-send", "--open-dingtalk-id", peer, "--text", text,
                 "--uuid", sid, "--wait-delivery", "--yes")
    require(not result.get("conversationId") or result["conversationId"] == cid, "回执会话不匹配")
    require(not result.get("idempotencyKey") or result["idempotencyKey"] == sid, "回执不匹配")
    require(result.get("deliveryStatus") in ("delivered", "unknown"), "投递未确认")
    # The actual outgoing message and the random answer in the original DM
    # are required even when the send API reports successful delivery.
    deadline = time.monotonic() + 150
    while time.monotonic() < deadline:
        time.sleep(3)
        new = since(history(run, cid), marker)
        if not new:
            continue
        require(new[0]["senderId"] != peer and (not owner or new[0]["senderId"] == owner)
                and new[0].get("text") == text,
                "未核对到本人本轮发言或出现其他消息")
        replies = new[1:]
        require(all(x["senderId"] == peer for x in replies), "单聊中途有其他输入")
        require(not hidden or all(hidden not in str(x.get("text")) for x in replies),
                "首轮提前透露第二段，无法验证续聊")
        matches = [x for x in replies if str(x.get("text", "")).strip() == answer]
        require(len(matches) <= 1, "回执重复")
        if matches:
            require(matches[0] == replies[-1], "回执后有其他消息")
            return matches[0]["messageId"], new[0]["senderId"]
    raise Stop("未在时限内回读到精确结果")


def exercise(args, run):
    cid = find_chat(run)
    before = history(run, cid)
    peer, owner = participants(before)
    bid = target(run, args)
    require(args.workdir.is_dir() and args.workdir.is_absolute(), "需要已连接的本机目录")
    print("已核对当前身份下的千问小钉单聊和空闲节点。", flush=True)
    if not args.send_two_dms:
        print("只读检查完成，未发送消息。")
        return
    require(re.fullmatch(r"[\w .()（）·-]{1,64}", args.name)
            and args.name.strip() == args.name, "节点名称不适合自动测试")
    original = session_map(args, bid)
    one, two = secrets.token_hex(12), secrets.token_hex(12)
    with tempfile.NamedTemporaryFile("w", prefix="DingTalkQ-check-", suffix=".txt",
                                     dir=args.workdir, encoding="ascii") as f:
        f.write(one + "\n" + two + "\n")
        f.flush()
        target_file = str(Path(f.name)) if getattr(args, "bot", "") else f"当前工作目录下的 {Path(f.name).name}"
        question = (f"请用本机节点「{args.name}」新开会话，只读 {target_file}，"
                    "记住两行内容，只回复第一行原文，不要输出第二行或解释。")
        print("正在验证本机读取和结果回传。", flush=True)
        marker, owner = ask(run, cid, peer, owner, before[-1]["messageId"], question, one, two)
    first = session_map(args, bid)
    print("首轮已核对，临时文件已删除。正在验证续聊。", flush=True)
    require(target(run, args) == bid, "节点绑定发生变化")
    question = f"继续刚才「{args.name}」的原会话，不调用工具，不再读文件，只回复刚才第二行的原文。"
    final, _ = ask(run, cid, peer, owner, marker, question, two)
    require(not since(history(run, cid), final), "末次回执后出现其他消息，请核对原会话")
    last = session_map(args, bid)
    print("通过：本机读取、首轮回传、删除文件后的上下文续聊及第二轮回传。")
    changes = {k: v for k, v in first.items() if original.get(k) != v}
    if len(changes) == 1 and first == last and set(first) >= set(original):
        print("目标绑定观察到一个新增或变更的会话映射，续聊后保持稳定。未独立核实两次执行的原生会话 ID。")
    else:
        print("未独立核实两轮原生会话 ID。")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--profile", required=True)
    p.add_argument("--workdir", required=True, type=Path)
    p.add_argument("--channel", choices=CHANNELS, required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--agent", default="")
    p.add_argument("--bot", default="")
    p.add_argument("--send-two-dms", action="store_true",
                   help="仅在用户明确授权本人小钉单聊两条自测消息后使用")
    args = p.parse_args()
    try:
        check_cli(args.profile)
        if args.channel == "orca":
            require(bool(args.agent) != bool(args.bot), "Orca 渠道须且仅须传入 --agent（普通 Chat）或 --bot（主 Bot）")
        else:
            require(not args.agent and not args.bot, "仅 Orca 渠道支持传入 --agent 或 --bot")
        with CLI.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            exercise(args, lambda *a, **kw: call("--profile", args.profile, *a, **kw))
    except (Exception, KeyboardInterrupt) as exc:
        print(str(exc) if isinstance(exc, Stop) else "环境、并发或数据校验失败，自测未完成。", file=sys.stderr)
        if args.send_two_dms:
            print("请核对原单聊和本机任务，勿自动重发。", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
