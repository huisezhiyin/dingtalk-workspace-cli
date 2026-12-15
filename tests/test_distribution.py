"""Exercise the shipped scripts without real DWS identities, messages or nodes."""
import hashlib
import os
import posixpath
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import test_setup

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from distribution import build


class Packages(unittest.TestCase):
    def test_release_is_information_only(self):
        name, files = build.render("release")
        self.assertEqual(name, "dingtalkq-runner")
        self.assertEqual(set(files), {"SKILL.md", "agents/openai.yaml"})
        self.assertIn(build.STABLE, files["SKILL.md"])
        self.assertNotIn("setup.zsh", files["SKILL.md"])

    def test_zip_contents_integrity_and_links(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / "packs"
            build.build(path)
            with self.assertRaises(FileExistsError):
                build.build(path)
            self.assertEqual(len(list(path.glob("*.zip"))), 3)
            for edition in build.EDITIONS:
                name, files = build.render(edition)
                with ZipFile(path / (name + ".zip")) as archive:
                    self.assertEqual(set(archive.namelist()), {name + "/" + p for p in files})
                    for filename, contents in files.items():
                        self.assertEqual(archive.read(name + "/" + filename), contents.encode())
                        self.assertNotRegex(contents, r"@[A-Z_]+@")
                        if filename.endswith(".md"):
                            for ref in re.findall(r"\]\(([^)]+)\)", contents):
                                if ref.startswith("https://"):
                                    continue
                                link = posixpath.join(posixpath.dirname(filename), ref.split("#")[0])
                                self.assertIn(posixpath.normpath(link), files)
                            for block in re.findall(r"\x60{3}zsh\n(.*?)\x60{3}", contents, re.S):
                                subprocess.run(["/bin/zsh", "-fn"], input=block, text=True, check=True)

    def test_pins_and_edition_isolation(self):
        for edition in ("beta", "dev"):
            _, files = build.render(edition)
            setup = files["scripts/setup.zsh"]
            probe = files["scripts/selftest.py"]
            subprocess.run(["/bin/zsh", "-fn"], input=setup, text=True, check=True)
            compile(probe, "probe", "exec")
            for script, doc in ((setup, "onboarding"), (probe, "selftest")):
                self.assertIn(hashlib.sha256(script.encode()).hexdigest(), files[f"references/{doc}.md"])
            binary = re.search(r"^bin_sha=(\w+)$", setup, re.M)[1]
            self.assertIn(binary, probe)
            self.assertIn(re.search(r"^bundle=(.+)$", setup, re.M)[1], probe)
            if edition == "beta":
                self.assertIn(build.OFFICIAL, setup)
                self.assertNotIn("orca bot list", setup)
                self.assertNotIn("--orca-bot", setup)
                self.assertNotIn("--bot", probe)
                # Only the guide itself comes from the fork. DWS is official.
                self.assertNotIn("huisezhiyin", setup + probe)
                self.assertNotIn("orca-preview-", "".join(files.values()))
                for filename, content in files.items():
                    if filename.endswith(".md"):
                        self.assertNotIn("--bot", content)
            else:
                self.assertEqual(setup, build.read(build.ROOT / "scripts/setup.zsh"))
                self.assertEqual(probe, build.read(build.ROOT / "scripts/selftest.py"))

    def test_link_bootstrap_verifies_edition_and_files(self):
        for edition in ("beta", "dev"):
            name, files = build.render(edition)
            page = files["SKILL.md"]
            self.assertIn(f"/blob/{name}/SKILL.md", page)
            command = re.search(r"\x60{3}zsh\n(.*?)\x60{3}", page, re.S)[1]
            url = f"https://github.com/huisezhiyin/dingtalk-workspace-cli/archive/refs/heads/{name}.zip"
            self.assertIn(url, command)
            with tempfile.TemporaryDirectory(prefix="skill test ") as tmp:
                # macOS mktemp with no template can ignore TMPDIR. Keep all
                # extracted fixtures (including failed checks) inside this test.
                command = command.replace('/usr/bin/mktemp -d)', '/usr/bin/mktemp -d "$TMPDIR/guide.XXXXXXXX")')
                stub = Path(tmp) / "curl"
                stub.write_text('#!/bin/zsh -f\n[[ $argv[-3] == "$URL" && $argv[-2] == -o ]] || exit 2\n'
                                'cp "$TMPDIR/source.zip" "$argv[-1]"\n')
                stub.chmod(0o700)
                command = command.replace("/usr/bin/curl", '"$TMPDIR/curl"')
                other = build.render("beta" if edition == "dev" else "dev")[1]
                for change in ("ok", "scripts/setup.zsh", "scripts/selftest.py",
                               "references/onboarding.md", "wrong-edition"):
                    with self.subTest(edition=edition, change=change):
                        payload = other if change == "wrong-edition" else files
                        with ZipFile(Path(tmp) / "source.zip", "w") as archive:
                            for path, data in payload.items():
                                archive.writestr(f"dingtalk-workspace-cli-{name}/{path}",
                                                 data + ("changed" if change == path else ""))
                        p = subprocess.run(["/bin/zsh", "-f", "-c", command], cwd=tmp,
                                           env=dict(os.environ, TMPDIR=tmp, URL=url),
                                           text=True, capture_output=True, timeout=15)
                        if change == "ok":
                            self.assertEqual(p.returncode, 0, p.stderr)
                            root = Path(p.stdout.split("skill_dir=")[1].strip())
                            self.assertTrue(root.resolve().is_relative_to(Path(tmp).resolve()))
                            self.assertEqual((root / "SKILL.md").read_text(), page)
                        else:
                            self.assertNotEqual(p.returncode, 0)
                            self.assertNotIn("skill_dir=", p.stdout)

    def test_beta_uses_real_shared_fixtures(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / "packs"
            build.build(path)
            with patch.object(test_setup, "ROOT", path / "dingtalkq-runner-beta"):
                cases = [test_setup.SetupTest("test_" + name) for name in (
                    "direct_channels_do_not_use_orca", "visibility_hint_without_raw_output",
                    "duplicate_busy_and_missing_list", "corrupt_existing_binary",
                    "sole_orca_agent_without_default", "ambiguous_expired_or_unknown",
                )]
                result = unittest.TestSuite(cases).run(unittest.TestResult())
                self.assertTrue(result.wasSuccessful(), result.failures + result.errors)

    def test_beta_chat_never_launches_a_bot(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / "packs"
            build.build(path)
            with patch.object(test_setup, "ROOT", path / "dingtalkq-runner-beta"):
                fixture = test_setup.SetupTest()
                self.addCleanup(fixture.doCleanups)
                fixture.setUp()
                args = ["start", "--org", "钉钉", "--channel", "orca"]
                self.assertIn("仅支持 Orca Chat", fixture.invoke(*args, "--bot", "main", ok=False))
                fixture.env["DWS_ORCA_BOT"] = "main"
                self.assertIn("DWS_ORCA_BOT", fixture.invoke(*args, ok=False))
                fixture.env.pop("DWS_ORCA_BOT")
                fixture.invoke(*args, "--agent", "codex")
                self.assertIn("--orca-agent\ncodex\n", fixture.log.read_text())
                self.assertNotIn("--orca-bot", fixture.log.read_text())
