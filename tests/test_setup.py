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
      list) echo "$RESULT"; exit "$LIST_RC";;
      connect) printf "%s\\n" "$@" >> "$HOME/connect";;
      *) exit 42;;
    esac;;
  *) exit 43;;
esac''')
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

    def invoke(self, *args, ok=True):
        p = subprocess.run(["/bin/zsh", "-f", self.script, *args, "--workdir", self.work],
                           env=self.env, text=True, capture_output=True, timeout=10)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        if not ok:
            self.assertFalse(self.log.exists())
        return p.stdout + p.stderr

    def test_profile_and_override(self):
        self.invoke("start", "--org", "钉钉", "--agent", "opencode2", "--name", "orca1")
        self.assertEqual(self.log.read_text().splitlines(), [
            "--profile", "a:u", "dev", "runner", "connect", "--channel", "orca",
            "--orca-agent", "opencode2", "--name", "orca1", "--agent-workdir", str(self.work), "--yes"])

    def test_read_only_and_default(self):
        self.assertIn("Orca-Codex", self.invoke("check", "--profile", "a:u"))
        self.env["DWS_ORCA_AGENT"] = "opencode2"
        self.assertIn("Orca-OpenCode2", self.invoke("check", "--org", "other"))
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
            self.invoke("start", "--name", "orca1", "--profile", "a:u", ok=False)
        self.env["RESULT"] = '{"ok":true,"data":{}}'
        self.invoke("start", "--org", "other", ok=False)

    def test_permission_failure(self):
        self.env.update(RESULT="ENTERPRISE_NOT_AUTHORIZED", LIST_RC="1")
        self.assertIn("未授权", self.invoke("start", "--org", "other", ok=False))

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
