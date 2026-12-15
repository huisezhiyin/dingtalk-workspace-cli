"""Exercise the full read/send/read sequence with an in-memory DWS double."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import selftest as st


class DmTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        self.args = SimpleNamespace(workdir=self.work, profile="corp:user", name="工作 Mac",
                                    channel="codex", agent="", send_two_dms=True)
        self.node = dict(name=self.args.name, state="ready", channel="codex", online=True,
                         activeTasks=0, workspaceName=self.work.name, bindingId="b1")
        self.dm = dict(type="direct", name=st.BOT, nameKnown=True, conversationId="private")
        self.chats = [self.dm, dict(self.dm, type="group", conversationId="group")]
        self.complete = True
        self.rows = []
        self.add("me", "hello")
        self.add("bot", "welcome")
        self.sent = []
        self.mode = ""
        self.output = StringIO()
        for mock in [patch.object(st.time, "sleep"), patch.object(st, "session_map", return_value={})]:
            mock.start()
            self.addCleanup(mock.stop)

    def add(self, peer, text):
        self.rows.append(dict(senderId=peer, sender=st.BOT if peer == "bot" else "本人",
                              conversationId="private", messageId=str(len(self.rows)), text=text))

    def run_dws(self, *cmd, **kwargs):
        def arg(key):
            return cmd[cmd.index(key) + 1]

        if cmd[:2] == ("chat", "+recent-conversations"):
            return {"data": dict(complete=self.complete, conversations=self.chats)}
        if cmd[:2] == ("dev", "runner"):
            return {"data": {"items": [self.node]}}
        if cmd[:2] == ("chat", "+chat-messages"):
            self.assertEqual(arg("--group"), "private")
            return {"messages": list(reversed(self.rows))}
        self.assertEqual(cmd[:2], ("chat", "+messages-send"))
        self.assertEqual(arg("--open-dingtalk-id"), "bot")
        self.assertNotIn("--group", cmd)
        self.assertIn("--yes", cmd)
        self.assertIn("--wait-delivery", cmd)
        text = arg("--text")
        self.sent.append(arg("--uuid"))
        if self.mode == "uncertain":
            raise st.Stop("unknown")
        self.add("me", text)
        if len(self.sent) == 1:
            f, = self.work.iterdir()
            self.assertIn(f.name, text)
            self.assertEqual(f.stat().st_mode & 0o777, 0o600)
            self.a, self.b = f.read_text().splitlines()
            self.assertNotEqual(self.a, self.b)
            self.assertNotIn(self.a, text)
            self.assertNotIn(self.b, text)
            if self.mode == "interrupted":
                self.add("me", "other")
            if self.mode == "leak":
                self.add("bot", self.b)
            if self.mode == "rebind":
                self.node["bindingId"] = "another"
            if self.mode != "timeout":
                self.add("bot", self.a)
            if self.mode == "duplicate":
                self.add("bot", self.a)
        else:
            self.assertEqual(list(self.work.iterdir()), [])
            self.assertNotIn(self.b, text)
            self.add("bot", self.b)
        return {"deliveryStatus": "delivered", "conversationId": "wrong" if self.mode == "wrong" else "private"}

    def exercise(self):
        with redirect_stdout(self.output):
            st.exercise(self.args, self.run_dws)

    def test_two_turns(self):
        self.exercise()
        self.assertEqual(len(self.sent), 2)
        self.assertEqual(len(set(self.sent)), 2)
        self.assertIn("通过", self.output.getvalue())
        self.assertNotIn(self.b, self.output.getvalue())

    def test_read_only(self):
        self.args.send_two_dms = False
        self.exercise()
        self.assertFalse(self.sent)
        self.assertFalse(list(self.work.iterdir()))

    def test_reject_ambiguous(self):
        self.chats.append(dict(self.dm, conversationId="other"))
        with self.assertRaises(st.Stop):
            self.exercise()
        self.assertFalse(self.sent)

    def test_group_only(self):
        self.chats.pop(0)
        with self.assertRaises(st.Stop):
            self.exercise()
        self.assertFalse(self.sent)

    def test_incomplete_discovery(self):
        self.complete = False
        with self.assertRaises(st.Stop):
            self.exercise()
        self.assertFalse(self.sent)

    def test_busy(self):
        self.node["activeTasks"] = 1
        with self.assertRaises(st.Stop):
            self.exercise()
        self.assertFalse(self.sent)

    def test_no_resend(self):
        for mode in ("uncertain", "interrupted", "duplicate", "leak", "wrong", "rebind", "timeout"):
            with self.subTest(mode=mode):
                self.mode = mode
                self.node["bindingId"] = "b1"
                self.sent.clear()
                self.rows = self.rows[:2]
                with patch.object(st.time, "monotonic", side_effect=[0, 1, 151]), self.assertRaises(st.Stop):
                    self.exercise()
                self.assertEqual(len(self.sent), 1)
                self.assertEqual(list(self.work.iterdir()), [])


    def test_orca_bot_mode_uses_full_path_and_bot_session_store(self):
        self.args = SimpleNamespace(workdir=self.work, profile="corp:user", name="Orca-Bots",
                                    channel="orca", agent="", bot="bot-main-1", send_two_dms=True)
        self.node = dict(name=self.args.name, state="ready", channel="orca", online=True,
                         activeTasks=0, workspaceName=self.work.name, bindingId="b1")
        self.exercise()
        self.assertEqual(len(self.sent), 2)
        self.assertIn(str(self.work), self.rows[2]["text"])
        self.assertIn("通过", self.output.getvalue())


if __name__ == "__main__":
    unittest.main()
