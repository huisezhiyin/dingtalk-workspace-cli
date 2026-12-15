"""Offline macOS smoke tests. All DWS, Orca and launchctl calls use fixtures."""
import hashlib
import json
import os
from pathlib import Path
import plistlib
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SetupTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "test home"
        self.home.mkdir()
        self.work = self.home / "测试 & demo"
        self.work.mkdir()
        self.script = self.home / "setup.zsh"
        self.cli = self.home / "runner"
        self.log = self.home / "connect"
        self.env = dict(HOME=str(self.home), PATH=str(self.home) + ":" + os.environ["PATH"],
                        PROFILES=json.dumps({"profiles": [
                            dict(status="active", profile="a:u", corpName="企业AI事业部"),
                            dict(status="active", profile="b:u", corpName="other"),
                            dict(status="expired", profile="a:x", corpName="企业AI事业部")
                        ]}), RESULT='{"ok":true,"data":{"items":[]}}')
        self.executable("orca", '''echo '{"ok":true,"result":{"agents":[{"id":"codex","default":true},{"id":"opencode2"}]}}' ''')
        self.executable("launchctl", 'printf "%s\\n" "$@" > "$HOME/bootstrap"')
        self.executable("runner", '''
case "$1" in
  profile) echo "$PROFILES";;
  --profile)
    case "$5" in
      detect) echo "$DETECT";;
      list) echo "$RESULT"; exit "$LIST_RC";;
      connect) printf "%s\\n" "$@" >> "$HOME/connect";;
      *) exit 42;;
    esac;;
  *) exit 43;;
esac''')
        self.env["DETECT"] = json.dumps(dict(ok=True, data=dict(
            installedChannels=["codex"], items=[dict(channel="codex", installed=True, path="/bin/sh")])))
        self.env["LIST_RC"] = "0"
        # Isolate the executable and signature check. Keep the real hash check.
        s = (ROOT / "scripts/setup.zsh").read_text()
        s = s.replace('dir="$base/$bundle"', 'dir="$HOME"').replace('cli="$dir/dws-runner"', 'cli="$dir/runner"')
        s = s.replace('/usr/bin/codesign --verify --strict "$cli"', ":")
        s = s.replace(next(l for l in s.splitlines() if l.startswith("bin_sha=")),
                      "bin_sha=" + hashlib.sha256(self.cli.read_bytes()).hexdigest())
        self.script.write_text(s)

    def executable(self, name, body):
        path = self.home / name
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o700)

    def invoke(self, *args, ok=True, default_dir=False):
        opts = [] if default_dir else ["--workdir", self.work]
        p = subprocess.run(["/bin/zsh", "-f", self.script, *args, *opts],
                           env=self.env, text=True, capture_output=True, timeout=10)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        if not ok:
            self.assertFalse(self.log.exists())
        return p.stdout + p.stderr

    def test_workspace_names_and_legacy_reconnect(self):
        legacy = self.home / "Orca-Demo"
        legacy.mkdir()
        args = ["check", "--org", "钉钉", "--channel"]
        self.assertIn(str(legacy), self.invoke(*args, "orca", default_dir=True))
        base = self.home / "Library/Application Support/DingTalkQ"
        for channel, name in [("codex", "Runner"), ("orca", "Orca-DingTalkQ-Bridge")]:
            (base / name).mkdir(parents=True)
            self.assertIn(str(base / name), self.invoke(*args, channel, default_dir=True))
        self.assertTrue(legacy.is_dir())

    def test_auto_uses_host_or_only_choice_and_keeps_explicit_targets(self):
        args = ["check", "--org", "钉钉", "--channel"]
        self.assertIn("DingTalkQ-codex", self.invoke(*args, "auto"))
        data = json.loads(self.env["DETECT"])
        # Direct opencode is not auto-selected; OpenCode runs through Orca.
        data["data"]["items"].append(dict(channel="opencode", installed=True, path="/bin/sh"))
        data["data"]["detectedChannel"] = "opencode"
        data["data"]["installedChannels"].append("opencode")
        self.env["DETECT"] = json.dumps(data)
        self.assertNotIn("opencode", self.invoke("detect", "--org", "钉钉"))
        self.assertIn("DingTalkQ-codex", self.invoke(*args, "auto"))
        self.assertIn("请通过 Orca 使用 OpenCode", self.invoke(*args, "opencode", ok=False))
        data["data"]["items"].append(dict(channel="claudecode", installed=True, path="/bin/sh"))
        data["data"]["detectedChannel"] = ""
        self.env["DETECT"] = json.dumps(data)
        self.assertIn("claudecode、codex", self.invoke(*args, "auto", ok=False))
        data["data"]["detectedChannel"] = "claudecode"
        self.env["DETECT"] = json.dumps(data)
        self.assertIn("DingTalkQ-claudecode", self.invoke(*args, "auto"))
        self.env["DWS_AGENT_CHANNEL"] = "pi"
        self.assertIn("未改派", self.invoke(*args, "auto", ok=False))
        self.assertIn("DingTalkQ-codex", self.invoke(*args, "codex"))
        self.assertIn("Orca-OpenCode2", self.invoke(*args, "auto", "--agent", "opencode2"))
        self.invoke("start", "--channel", "auto", ok=False)
        self.assertFalse(self.log.exists())

    def test_status_auto_and_binding_guidance(self):
        self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=[
            dict(name="old", channel="codex", online=False, state="ready")])))
        self.assertIn("old", self.invoke("status", "--org", "钉钉", "--channel", "auto"))
        help_text = self.invoke("check", "--org", "钉钉", "--agent", "opencode2")
        self.assertIn("Orca / OpenCode 2", help_text)
        self.assertIn("尚未连接", help_text)
        for phrase in ("1+2", "引用回复", "看看我的本机节点", "解绑"):
            self.assertNotIn(phrase, help_text)
        self.assertNotIn("other", self.invoke("check", "--org", "missing", ok=False))
        self.assertFalse(self.log.exists())

    def test_only_show_management_help_for_conflicts(self):
        self.assertNotIn("--profile", self.invoke("check", "--channel", "auto", ok=False))
        items = [dict(name="办公电脑", channel="codex", online=False)] * 2
        self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=items)))
        hint = self.invoke("check", "--org", "钉钉", "--name", "办公电脑", "--channel", "codex", ok=False)
        self.assertIn("看看我的本机节点", hint)
        self.assertNotIn("binding", hint)

    def test_sole_orca_agent_without_default(self):
        self.executable("orca", """echo '{"ok":true,"result":{"agents":[{"id":"opencode2"}]}}' """)
        self.assertIn("Orca-OpenCode2", self.invoke("check", "--org", "钉钉", "--channel", "orca"))
        self.invoke("start", "--org", "钉钉", "--agent", "codex", ok=False)

    def test_direct_channels_do_not_use_orca(self):
        self.executable("orca", 'touch "$HOME/orca-called"; exit 1')
        self.env["DWS_ORCA_AGENT"] = "opencode2"
        for channel in ["codex", "claudecode", "qoder", "qoderwork",
                        "pi", "codebuddy", "workbuddy"]:
            with self.subTest(channel=channel):
                self.env["DETECT"] = json.dumps(dict(ok=True, data=dict(
                    items=[dict(channel=channel, installed=True, path="/bin/sh")])))
                self.assertIn("DingTalkQ-" + channel, self.invoke("check", "--org", "钉钉", "--channel", channel))
                self.invoke("start", "--profile", "a:u", "--channel", channel, "--name", "办公 Mac")
                self.assertEqual(self.log.read_text().splitlines(), [
                    "--profile", "a:u", "dev", "runner", "connect", "--channel", channel,
                    "--name", "办公 Mac", "--agent-workdir", str(self.work), "--yes"])
                self.log.unlink()
        self.assertFalse((self.home / "orca-called").exists())

    def test_detect_and_reject_wrong_channel(self):
        self.assertIn("codex", self.invoke("detect", "--profile", "a:u"))
        for args in [[], ["--channel", "unknown"], ["--channel", "qoder"],
                     ["--channel", "codex", "--agent", "opencode2"]]:
            self.invoke("start", "--org", "other", *args, ok=False)
        self.env["DWS_AGENT_CMD"] = "test"
        self.invoke("start", "--org", "other", "--channel", "codex", ok=False)

    def test_mixed_channel_status_and_collision(self):
        rows = [
            dict(name="办公", channel="codex", online=True, state="ready"),
            dict(name="家", channel="orca", online=True, state="ready"),
            dict(name="已停用", channel="orca", online=False, state="disabled"),
            dict(name="已吊销", channel="codex", online=False, state="revoked"),
        ]
        self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=rows)))
        result = self.invoke("status", "--profile", "a:u")
        self.assertIn("codex", result)
        self.assertIn("orca", result)
        self.assertNotIn("已停用", result)
        self.assertNotIn("已吊销", result)
        self.assertNotIn("orca", self.invoke("status", "--profile", "a:u", "--channel", "codex"))
        self.assertIn("同名", self.invoke("start", "--name", "家", "--profile", "a:u", "--channel", "codex", ok=False))

    def test_orca_symlink_workdir_preserves_registered_path(self):
        link = self.home / "symlink-proj"
        link.symlink_to(self.work)
        self.executable("orca", f'''
case "$1 $2" in
  "worktree show")
    for a in "$@"; do
      if [ "$a" = "path:{link}" ]; then echo '{{"ok":true}}'; exit 0; fi
    done
    echo '{{"ok":false,"error":{{"code":"selector_not_found"}}}}'; exit 1 ;;
  "agent installed")
    echo '{{"ok":true,"result":{{"agents":[{{"id":"opencode2","default":true}}]}}}}' ;;
esac''')
        out = self.invoke("check", "--org", "钉钉", "--channel", "orca", "--workdir", str(link), default_dir=True)
        self.assertIn(f"工作目录  {link}", out)

    def test_offline_reconnect_requires_consistent_channel(self):
        row = dict(name="办公", channel="codex", online=False, state="ready")
        disabled_codex = dict(name="办公", channel="codex", online=False, state="disabled")
        revoked_codex = dict(name="办公", channel="codex", online=False, state="revoked")
        args = ["start", "--org", "钉钉", "--name", "办公", "--channel"]
        self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=[row, row])))
        self.assertIn("不唯一", self.invoke(*args, "codex", ok=False))
        self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=[row])))
        self.assertIn("渠道不同", self.invoke(*args, "orca", ok=False))
        self.invoke(*args, "codex")
        self.assertNotIn("--binding-id", self.log.read_text())
        self.log.unlink()
        # Disabled/revoked history must not block channel switch or single active reconnect.
        self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=[disabled_codex, revoked_codex])))
        self.invoke(*args, "orca")
        self.log.unlink()
        self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=[row, disabled_codex])))
        self.invoke(*args, "codex")
        self.log.unlink()

    def test_opencode2_displays_internal_id_and_prepare_creates_default_workspaces(self):
        out = self.invoke("check", "--org", "钉钉", "--agent", "opencode2")
        self.assertIn("Orca / OpenCode 2 (opencode2)", out)
        self.invoke("prepare", default_dir=True)
        base = self.home / "Library/Application Support/DingTalkQ"
        self.assertTrue((base / "Runner").is_dir())
        self.assertTrue((base / "Orca-DingTalkQ-Bridge").is_dir())

    def test_direct_login_item(self):
        self.invoke("login-agent", "--profile", "a:u", "--channel", "codex")
        f, = (self.home / "Library/LaunchAgents").glob("*.plist")
        cfg = plistlib.loads(f.read_bytes())
        self.assertTrue(cfg["Label"].startswith("com.dingtalkq.codex."))
        self.assertNotIn("--orca-agent", cfg["ProgramArguments"])
        self.assertTrue(cfg["EnvironmentVariables"]["PATH"].startswith("/bin:"))

    def test_profile_and_override(self):
        self.invoke("start", "--org", "钉钉", "--agent", "opencode2", "--name", "orca1")
        self.assertEqual(self.log.read_text().splitlines(), [
            "--profile", "a:u", "dev", "runner", "connect", "--channel", "orca",
            "--orca-agent", "opencode2", "--name", "orca1", "--agent-workdir", str(self.work), "--yes"])

    def test_read_only_and_default(self):
        self.assertIn("Orca-Codex", self.invoke("check", "--profile", "a:u", "--channel", "orca"))
        self.env["DWS_ORCA_AGENT"] = "opencode2"
        self.assertIn("Orca-OpenCode2", self.invoke("check", "--org", "other", "--channel", "orca"))
        self.invoke("status", "--org", "other")
        self.assertFalse(self.log.exists())

    def test_ambiguous_expired_or_unknown(self):
        self.invoke("start", ok=False)
        self.invoke("start", "--profile", "a:x", ok=False)
        self.invoke("start", "--org", "other", "--agent", "missing", ok=False)
        self.invoke("start", "--org", "other", "--profile", "a:u", ok=False)
        self.env["PROFILES"] = self.env["PROFILES"].replace("expired", "active")
        self.invoke("start", "--org", "钉钉", ok=False)

    def test_duplicate_busy_and_missing_list(self):
        for row in [dict(online=True), dict(online=False, activeTasks=1)]:
            self.env["RESULT"] = json.dumps(dict(ok=True, data=dict(items=[dict(name="orca1", **row)])))
            self.assertIn("同名", self.invoke("start", "--name", "orca1", "--profile", "a:u", "--channel", "orca", ok=False))
        self.env["RESULT"] = '{"ok":true,"data":{}}'
        self.invoke("start", "--org", "other", ok=False)

    def test_permission_failure(self):
        self.env.update(RESULT="ENTERPRISE_NOT_AUTHORIZED", LIST_RC="1")
        self.assertIn("未授权", self.invoke("start", "--org", "other", ok=False))

    def test_profile_alias_hint(self):
        out = self.invoke("check", "--profile", "钉钉", ok=False)
        self.assertIn("corpId:userId", out)
        self.assertIn("--org 钉钉", out)

    def test_visibility_hint_without_raw_output(self):
        for rc, msg in [("1", "GRAY_NOT_ENABLED"), ("0", "当前账号无可见指令")]:
            self.env.update(RESULT=msg + " private-detail", LIST_RC=rc)
            out = self.invoke("start", "--org", "钉钉", "--channel", "orca", ok=False)
            self.assertIn("DWS dev runner 灰度", out)
            self.assertNotIn("private-detail", out)
        self.env["DETECT"] = '{"ok":false,"code":"gray_not_enabled"}'
        self.assertIn("DWS dev runner 灰度", self.invoke("detect", "--org", "钉钉", ok=False))

    def test_orca_rejects_terminal_model_conflict_and_permission_overrides(self):
        self.env["DWS_ORCA_TERMINAL"] = "term_1"
        out = self.invoke("check", "--org", "钉钉", "--channel", "orca", ok=False)
        self.assertIn("DWS_ORCA_TERMINAL", out)
        self.env.pop("DWS_ORCA_TERMINAL", None)
        self.env["DWS_AGENT_PERMISSION_MODE"] = "bypass"
        out2 = self.invoke("check", "--org", "钉钉", "--channel", "orca", ok=False)
        self.assertIn("权限", out2)
        self.env.pop("DWS_AGENT_PERMISSION_MODE", None)
        self.assertIn("不要同时指定", self.invoke("check", "--org", "钉钉", "--channel", "orca", "--bot", "b1", "--agent", "codex", ok=False))
        self.assertIn("仅用于 Orca", self.invoke("check", "--org", "钉钉", "--channel", "codex", "--bot", "b1", ok=False))

    def test_orca_bots_mode_auto_single_explicit_and_env_strip(self):
        self.executable("orca", '''
if [ -n "$ORCA_AGENT_SESSION_ID$ORCA_STRUCTURED_SESSION$ORCA_AGENT_SESSION_SPAWN_TOKEN$ORCA_TERMINAL_HANDLE" ]; then
  echo "caller_env_leaked" >&2
  exit 99
fi
case "$1 $2" in
  "bot list")
    echo "$ORCA_BOTS_JSON" ;;
  "worktree show")
    echo '{"ok":false,"error":{"code":"selector_not_found"}}'; exit 1 ;;
  "agent installed")
    echo '{"ok":true,"result":{"agents":[{"id":"codex","default":true}]}}' ;;
esac''')
        # Single local unpaused bot (remote bot ignored): auto-enters Orca Bots mode even if workdir is unopened in Orca.
        self.env["ORCA_BOTS_JSON"] = json.dumps(dict(ok=True, result=dict(bots=[
            dict(id="bot-main-1", name="Codex Bot", paused=False, server=None),
            dict(id="bot-remote-1", name="Remote Bot", paused=False, server="srv-1"),
        ])))
        self.env["ORCA_AGENT_SESSION_ID"] = "sess-parent"
        self.env["ORCA_STRUCTURED_SESSION"] = "1"
        self.env["ORCA_AGENT_SESSION_SPAWN_TOKEN"] = "tok-parent"
        self.env["ORCA_TERMINAL_HANDLE"] = "term_parent"
        out = self.invoke("check", "--org", "钉钉", "--channel", "orca")
        self.assertIn("Orca-Bots", out)
        self.assertIn("主 Bot: Codex Bot", out)
        self.invoke("start", "--org", "钉钉", "--channel", "orca", "--name", "MacBots")
        self.assertEqual(self.log.read_text().splitlines(), [
            "--profile", "a:u", "dev", "runner", "connect", "--channel", "orca",
            "--orca-bot", "bot-main-1", "--name", "MacBots", "--agent-workdir", str(self.work), "--yes"])
        self.log.unlink()

        # Multiple local unpaused bots: refuses guessing and lists candidates with agent/specialty; explicit --bot resolves by name (case-insensitive).
        self.env["ORCA_BOTS_JSON"] = json.dumps(dict(ok=True, result=dict(bots=[
            dict(id="bot-main-1", name="Codex Bot", agent="codex", specialty=None, paused=False, server=None),
            dict(id="bot-sec-2", name="交班小助手", agent="codex", specialty="只读整理交班记录", paused=False, server=None),
            dict(id="bot-paused-3", name="暂停助手", agent="codex", specialty=None, paused=True, server=None),
        ])))
        amb = self.invoke("check", "--org", "钉钉", "--channel", "orca", ok=False)
        self.assertIn("Codex Bot (bot-main-1) · agent=codex · 通用", amb)
        self.assertIn("交班小助手 (bot-sec-2) · agent=codex · 专长: 只读整理交班记录", amb)
        self.assertIn("优先选用通用 Bot", amb)
        self.assertIn("--bot", amb)

        self.invoke("start", "--org", "钉钉", "--bot", "codex bot", "--name", "MyBots")
        self.assertEqual(self.log.read_text().splitlines(), [
            "--profile", "a:u", "dev", "runner", "connect", "--channel", "orca",
            "--orca-bot", "bot-main-1", "--name", "MyBots", "--agent-workdir", str(self.work), "--yes"])
        self.log.unlink()

        # Paused, missing, and model-override checks.
        self.assertIn("已暂停", self.invoke("check", "--org", "钉钉", "--bot", "暂停助手", ok=False))
        self.assertIn("未找到", self.invoke("check", "--org", "钉钉", "--bot", "不存在", ok=False))
        self.env["DWS_AGENT_MODEL"] = "gpt-5"
        self.assertIn("DWS_AGENT_MODEL", self.invoke("check", "--org", "钉钉", "--bot", "bot-main-1", ok=False))
        self.env.pop("DWS_AGENT_MODEL", None)

        # login-agent with --bot writes --orca-bot into plist.
        self.invoke("login-agent", "--profile", "b:u", "--bot", "bot-sec-2", "--name", "BotsDaemon")
        f, = (self.home / "Library/LaunchAgents").glob("*.plist")
        cfg = plistlib.loads(f.read_bytes())
        self.assertIn("--orca-bot", cfg["ProgramArguments"])
        self.assertIn("bot-sec-2", cfg["ProgramArguments"])
        self.assertNotIn("--orca-agent", cfg["ProgramArguments"])

        # Explicit bots_disabled error prints clear Enable bots guidance.
        self.env["ORCA_BOTS_JSON"] = '{"ok":false,"error":{"code":"bots_disabled"}}'
        self.assertIn("Enable bots", self.invoke("check", "--org", "钉钉", "--bot", "codex bot", ok=False))

    def test_prepare_persists_helper_and_oacp_tmpdir_is_restored(self):
        self.invoke("prepare", default_dir=True)
        saved = self.home / "Library/Application Support/DingTalkQ/Orca/setup.zsh"
        self.assertTrue(saved.is_file() and not saved.is_symlink())
        self.assertEqual(saved.stat().st_mode & 0o777, 0o700)
        self.assertEqual(saved.read_text(), self.script.read_text())

        # Verify /tmp/oacp-* TMPDIR is restored to DARWIN_USER_TEMP_DIR unless DWS_CONFIG_DIR isolates the session.
        self.executable("runner", '''
case "$1" in
  profile) echo "$PROFILES";;
  --profile)
    case "$5" in
      detect) echo "$DETECT";;
      list) echo "$RESULT"; exit "$LIST_RC";;
      connect) printf "TMPDIR=%s\\n" "$TMPDIR" > "$HOME/connect";;
      *) exit 42;;
    esac;;
  *) exit 43;;
esac''')
        s = self.script.read_text()
        s = s.replace(next(l for l in s.splitlines() if l.startswith("bin_sha=")),
                      "bin_sha=" + hashlib.sha256(self.cli.read_bytes()).hexdigest())
        self.script.write_text(s)
        darwin_tmp = subprocess.check_output(["/usr/bin/getconf", "DARWIN_USER_TEMP_DIR"], text=True).strip()
        self.env["TMPDIR"] = "/tmp/oacp-501/fake/run-1"
        self.invoke("start", "--profile", "a:u", "--channel", "codex")
        self.assertEqual(self.log.read_text().strip(), f"TMPDIR={darwin_tmp}")
        self.log.unlink()

        self.env["DWS_CONFIG_DIR"] = str(self.home / "isolated-cfg")
        self.invoke("start", "--profile", "a:u", "--channel", "codex")
        self.assertEqual(self.log.read_text().strip(), "TMPDIR=/tmp/oacp-501/fake/run-1")
        self.env.pop("DWS_CONFIG_DIR", None)
        self.env.pop("TMPDIR", None)

    def test_corrupt_existing_binary(self):
        self.cli.write_text("changed")
        self.assertIn("校验失败", self.invoke("prepare", ok=False))
        self.assertEqual(self.cli.read_text(), "changed")

    def test_opt_in_login_item(self):
        args = ["login-agent", "--profile", "b:u", "--name", "work & demo", "--agent", "opencode2"]
        self.invoke(*args)
        f, = (self.home / "Library/LaunchAgents").glob("*.plist")
        cfg = plistlib.loads(f.read_bytes())
        self.assertTrue(cfg["Label"].startswith("com.dingtalkq.orca."))
        self.assertTrue(cfg["RunAtLoad"])
        self.assertNotIn("KeepAlive", cfg)
        self.assertEqual(cfg["ProgramArguments"][2], "b:u")
        self.assertEqual(cfg["ProgramArguments"][-5:], ["--name", "work & demo", "--agent-workdir", str(self.work), "--yes"])
        self.assertEqual((self.home / "bootstrap").read_text().splitlines()[-1], str(f))
        self.invoke(*args, ok=False)
        self.assertEqual(cfg, plistlib.loads(f.read_bytes()))


if __name__ == "__main__":
    unittest.main()
