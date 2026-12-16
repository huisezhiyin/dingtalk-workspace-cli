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
    def test_release_is_full_official_dingtalk_skill(self):
        name, files = build.render("release")
        self.assertEqual(name, "dingtalkq-runner-release")
        self.assertIn("scripts/setup.zsh", files)
        self.assertIn("scripts/selftest.py", files)
        self.assertIn("SHA256SUMS", files)
        self.assertIn(build.STABLE, files["SKILL.md"])
        self.assertIn("--orca-bot", files["references/orca.md"])
        self.assertIn("企业AI事业部", files["SKILL.md"])
        self.assertIn("dws-ali", files["SKILL.md"])
        # Official release must never point to personal preview downloads.
        self.assertIn(build.OFFICIAL, files["scripts/setup.zsh"])
        self.assertNotIn("huisezhiyin", files["scripts/setup.zsh"] + files["scripts/selftest.py"])
        self.assertNotIn("orca-preview-", "".join(files.values()))
        self.assertNotIn("未经 Apple 公证", files["SKILL.md"])
        # Supports both Apple Silicon and Intel Mac tarballs.
        self.assertIn("dws-darwin-$arch.tar.gz", files["scripts/setup.zsh"])
        self.assertTrue(build.stable_pins_ready())
        self.assertIn(build.STABLE_ARM64_ARCHIVE, files["scripts/setup.zsh"])
        self.assertIn(build.STABLE_AMD64_ARCHIVE, files["scripts/setup.zsh"])
        self.assertIn(build.STABLE_ARM64_BIN, files["scripts/selftest.py"])
        self.assertIn(build.STABLE_AMD64_BIN, files["scripts/selftest.py"])

    def test_build_refuses_pending_stable_pins_by_default(self):
        with tempfile.TemporaryDirectory() as home:
            with patch.object(build, "STABLE_ARM64_ARCHIVE", "PENDING_SHA"):
                with self.assertRaises(ValueError):
                    build.build(Path(home) / "packs")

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
        for edition in ("release", "beta", "dev"):
            _, files = build.render(edition)
            setup = files["scripts/setup.zsh"]
            probe = files["scripts/selftest.py"]
            subprocess.run(["/bin/zsh", "-fn"], input=setup, text=True, check=True)
            compile(probe, "probe", "exec")
            for script, doc in ((setup, "onboarding"), (probe, "selftest")):
                self.assertIn(hashlib.sha256(script.encode()).hexdigest(), files[f"references/{doc}.md"])
            binary = re.search(r"^bin_sha=(\S+)$", setup, re.M)[1]
            self.assertIn(binary, probe)
            if edition == "release":
                self.assertIn(build.OFFICIAL, setup)
                self.assertIn("orca bot list", setup)
                self.assertIn("--orca-bot", setup)
                self.assertIn("--bot", probe)
                self.assertIn(f'bundle="DWS-Mac-$arch-{build.STABLE}"', setup)
                self.assertIn(f'Release/DWS-Mac-{{ARCH}}-{build.STABLE}/dws-runner', probe)
                self.assertNotIn("huisezhiyin", setup + probe)
                self.assertNotIn("orca-preview-", "".join(files.values()))
            elif edition == "beta":
                self.assertIn(build.OFFICIAL, setup)
                self.assertIn(re.search(r"^bundle=(.+)$", setup, re.M)[1], probe)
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
                self.assertIn(re.search(r"^bundle=(.+)$", setup, re.M)[1], probe)
                self.assertEqual(setup, build.read(build.ROOT / "scripts/setup.zsh"))
                self.assertEqual(probe, build.read(build.ROOT / "scripts/selftest.py"))

    def test_link_bootstrap_verifies_edition_and_files(self):
        for edition in ("release", "beta", "dev"):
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
                other = build.render("beta" if edition != "beta" else "dev")[1]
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

    def test_release_uses_real_shared_fixtures_including_orca_bots(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home) / "packs"
            build.build(path)
            with patch.object(test_setup, "ROOT", path / "dingtalkq-runner-release"):
                cases = [test_setup.SetupTest("test_" + name) for name in (
                    "direct_channels_do_not_use_orca",
                    "visibility_hint_without_raw_output",
                    "duplicate_busy_and_missing_list",
                    "corrupt_existing_binary",
                    "sole_orca_agent_without_default",
                    "ambiguous_expired_or_unknown",
                    "orca_bots_mode_auto_single_explicit_and_env_strip",
                    "orca_rejects_terminal_model_conflict_and_permission_overrides",
                )]
                result = unittest.TestSuite(cases).run(unittest.TestResult())
                self.assertTrue(result.wasSuccessful(), result.failures + result.errors)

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

    def test_release_prepare_supports_arm64_and_amd64_mac(self):
        import io
        import tarfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tarballs = {}
            hashes = {}
            for arch in ("arm64", "amd64"):
                payload = f"#!/bin/sh\necho dws-{arch}\n".encode()
                bin_sha = hashlib.sha256(payload).hexdigest()
                buf = io.BytesIO()
                with tarfile.open(fileobj=buf, mode="w:gz") as tf:
                    info = tarfile.TarInfo("./dws")
                    info.size = len(payload)
                    info.mode = 0o755
                    tf.addfile(info, io.BytesIO(payload))
                tar_bytes = buf.getvalue()
                tar_path = root / f"dws-darwin-{arch}.tar.gz"
                tar_path.write_bytes(tar_bytes)
                tarballs[arch] = tar_path
                hashes[arch] = (hashlib.sha256(tar_bytes).hexdigest(), bin_sha)

            with (
                patch.object(build, "STABLE_ARM64_ARCHIVE", hashes["arm64"][0]),
                patch.object(build, "STABLE_ARM64_BIN", hashes["arm64"][1]),
                patch.object(build, "STABLE_AMD64_ARCHIVE", hashes["amd64"][0]),
                patch.object(build, "STABLE_AMD64_BIN", hashes["amd64"][1]),
            ):
                packs = root / "packs"
                build.build(packs)
                setup_src = (packs / "dingtalkq-runner-release/scripts/setup.zsh").read_text()

            for arch, arm_val, uname_m in (("arm64", "1", "arm64"), ("amd64", "0", "x86_64")):
                with self.subTest(arch=arch):
                    home = root / f"home-{arch}"
                    bin_dir = root / f"bin-{arch}"
                    home.mkdir()
                    bin_dir.mkdir()
                    curl_stub = bin_dir / "curl"
                    curl_stub.write_text(
                        f'#!/bin/zsh -f\n'
                        f'[[ $argv[-3] == "{build.OFFICIAL}/download/{build.STABLE}/dws-darwin-{arch}.tar.gz" ]] || exit 2\n'
                        f'cp "{tarballs[arch]}" "$argv[-1]"\n'
                    )
                    curl_stub.chmod(0o700)
                    sysctl_stub = bin_dir / "sysctl"
                    sysctl_stub.write_text(f'#!/bin/sh\necho {arm_val}\n')
                    sysctl_stub.chmod(0o700)
                    uname_stub = bin_dir / "uname"
                    uname_stub.write_text(
                        f'#!/bin/sh\n'
                        f'if [ "$1" = "-m" ]; then echo {uname_m}; else echo Darwin; fi\n'
                    )
                    uname_stub.chmod(0o700)
                    script = root / f"setup-{arch}.zsh"
                    patched = (
                        setup_src
                        .replace("/usr/bin/curl", str(curl_stub))
                        .replace("/usr/sbin/sysctl", str(sysctl_stub))
                        .replace("$(uname ", f"$({uname_stub} ")
                        .replace('/usr/bin/codesign --verify --strict "$tmp/out/$bundle/dws-runner"', ":")
                        .replace('/usr/bin/codesign --verify --strict "$cli"', ":")
                    )
                    script.write_text(patched)
                    p = subprocess.run(
                        ["/bin/zsh", "-f", str(script), "prepare"],
                        env=dict(HOME=str(home), PATH=f"{bin_dir}:{os.environ['PATH']}"),
                        text=True, capture_output=True, timeout=15,
                    )
                    self.assertEqual(p.returncode, 0, p.stderr)
                    expected_dir = home / f"Library/Application Support/DingTalkQ/Release/DWS-Mac-{arch}-{build.STABLE}"
                    self.assertEqual(p.stdout.strip(), str(expected_dir))
                    self.assertTrue((expected_dir / "dws-runner").is_file())
                    self.assertTrue((home / "Library/Application Support/DingTalkQ/Release/setup.zsh").is_file())
