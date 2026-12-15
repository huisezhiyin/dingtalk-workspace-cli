"""Build local, self-contained skill folders and reproducible ZIPs in a new directory.

Run: python3 distribution/build.py /absolute/path/to/new-output
The existing raw-link guide stays on its pinned preview. Never fetch "latest".
"""
import argparse
from hashlib import sha256
from pathlib import Path
from textwrap import dedent, indent
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OFFICIAL = "https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/releases"
BETA = "v1.0.73-beta.3"
STABLE = "v1.0.72"
BETA_ARCHIVE = "3f4bcebe377e3e85b20f439b41d0967ace5083a4ab4c9cf1bb075d3a9aa343ac"
BETA_BIN = "02fe0a6d79a424e8868085e512ae55817e4d40111a9a1634e849cab3fd12471c"
# No second copy of the preview pins. Review the edition notes when updating them.
DEV = "95868df"
EDITIONS = {
    "release": ("正式版", STABLE, "查询官方稳定版能否接入小钉 Local Runner，说明开通条件和当前限制"),
    "beta": ("内测版", BETA, "用官方 Beta 连接 Codex、Claude Code、Qoder 或 Orca Chat 并验证续聊"),
    "dev": ("开发版", DEV, "用开发预览包连接本机工具和 Orca Chat，发现并调度本机 Orca Bots"),
}


def read(path):
    return path.read_text(encoding="utf-8")


def digest(content):
    return sha256(content.encode()).hexdigest()


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Review distribution source before repackaging: {old!r}")
    return text.replace(old, new)


def replace_block(text, start, end, replacement):
    """Replace a bounded section of the legacy standalone script. Fail on source drift."""
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Check section boundaries: {start!r}, {end!r}")
    a = text.index(start)
    b = text.index(end, a + len(start))
    return text[:a] + replacement + text[b:]


def beta_scripts(setup, probe):
    # Keep the legacy raw-link pair byte-identical. Share profile, detection,
    # readiness, worktree checks, launch agent and two-turn DM implementation.
    bundle = f"DWS-Mac-arm64-{BETA}"
    setup = replace_block(setup, 'base="$HOME/', 'dir="$base/$bundle"', f'''base="$HOME/Library/Application Support/DingTalkQ/Beta"
bundle={bundle}
release={OFFICIAL}/download/{BETA}
archive_sha={BETA_ARCHIVE}
bin_sha={BETA_BIN}
''')
    setup = replace_block(setup, '    "$release/$bundle.zip"', '  verify "$tmp/out/', '''    "$release/dws-darwin-arm64.tar.gz" -o "$tmp/dws.tar.gz"
  verify "$tmp/dws.tar.gz" "$archive_sha"
  mkdir -p "$tmp/out/$bundle"
  /usr/bin/tar -xOf "$tmp/dws.tar.gz" ./dws > "$tmp/out/$bundle/dws-runner"
  chmod 0700 "$tmp/out/$bundle/dws-runner"
''')
    setup = replace_once(setup, "pinned macOS preview", "official macOS beta")
    setup = replace_once(setup, "--bot Orca主Bot名或ID | ", "")
    setup = replace_once(setup, " bot='' node=", " node=")
    setup = replace_once(setup, '--bot) bot=$2 ;;', "--bot) fail '此版仅支持 Orca Chat，不能指定主 Bot。' ;;")
    setup = replace_block(setup, "# Older callers", "if [[ -n $agent ]]; then\n  [[ $channel", "")
    setup = replace_block(setup, 'if [[ -n $bot ]]; then\n  [[ $channel', "result=$(runner_query list", "")
    setup = replace_block(setup, '    bot=${bot:-', '      if orca worktree show --environment local --worktree "path:$work_abs" --json |', '''    [[ -z ${DWS_ORCA_BOT:-} ]] || fail '官方 Beta 仅支持 Orca Chat，请取消 DWS_ORCA_BOT 后重试。'
    agent=${agent:-${DWS_ORCA_AGENT:-}}
''')
    setup = replace_once(setup, "Orca（含 Chat 与 Bots）", "Orca Chat ")
    # Unnest the common Orca Chat branch.
    start = setup.index("      if orca worktree show")
    closing = "\n    fi"
    end = setup.index(closing + "\n    ;;\n  opencode)", start)
    setup = setup[:start] + indent(dedent(setup[start:end]), "    ") + setup[end+len(closing):]
    probe = replace_block(probe, "CLI = ROOT /", 'BOT = "千问小钉"', f'''CLI = ROOT / "Beta/{bundle}/dws-runner"
DIGEST = "{BETA_BIN}"
''')
    probe = replace_once(probe, '    p.add_argument("--bot", default="")\n', "")
    probe = replace_block(probe, "        check_cli(args.profile)", "        with CLI.open", '''        require(bool(args.agent) == (args.channel == "orca"), "仅 Orca Chat 需要 --agent")
        check_cli(args.profile)
''')
    return setup, probe


def render(edition):
    title, version, description = EDITIONS[edition]
    name = "dingtalkq-runner" + ("" if edition == "release" else "-" + edition)
    header = f"""---
name: {name}
description: {description}。适用于小钉 Local Runner {title}。
---

# 小钉连接本机 · {title}

"""
    intro = read(HERE / f"{edition}.md").replace("@VERSION@", version).replace("@NAME@", name)
    prompt = "查询正式版能否连接本机。" if edition == "release" else "检测本机可用工具，保留已有连接，先告诉我接入方案。"
    files = {
        "SKILL.md": header + intro,
        "agents/openai.yaml": f'''interface:
  display_name: "小钉连接本机 · {title}"
  short_description: "{description}"
  default_prompt: "用 ${name} {prompt}"
''',
    }
    if edition == "release":
        return name, files

    setup = read(ROOT / "scripts/setup.zsh")
    probe = read(ROOT / "scripts/selftest.py")
    if edition == "beta":
        setup, probe = beta_scripts(setup, probe)
    elif f"bundle=DWS-Orca-Mac-arm64-{DEV}\n" not in setup:
        raise ValueError("Review the Dev guide before changing the preview build")
    files["scripts/setup.zsh"] = setup
    files["scripts/selftest.py"] = probe
    refs = ROOT / "references"
    for topic in ("autostart", "organizations", "channels", "nodes", "orca", "sessions",
                  "usage", "troubleshooting", "onboarding", "selftest"):
        src = refs / f"{topic}.md"
        body = read(src)
        if topic in ("onboarding", "selftest"):
            body = read(HERE / src.name).replace("@SETUP@", digest(setup)).replace("@PROBE@", digest(probe))
            body = body.replace("@EDITION@", title).replace("@VERSION@", version)
            if topic == "selftest":
                body += "\n## 如何判定\n" + read(src).split("## 如何判定\n", 1)[1]
            arguments = read(HERE / "bot-args.md") if edition == "dev" else '  opts+=(--agent "${orca_id:?}")'
            if topic == "selftest":
                arguments = indent(arguments.replace("opts+=", "args+="), "  ")
            body = body.replace("@BOT_ARGS@", arguments.rstrip())
        elif edition == "beta" and topic not in ("organizations", "autostart"):
            body = read(HERE / "beta" / src.name)
        files[f"references/{src.name}"] = body
    # Pin both scripts and their instructions in the entry page. A cached
    # page must not silently bootstrap a different revision or edition.
    manifest = "".join(f"{digest(files[path])}  {path}\n" for path in sorted(files)
                       if path.startswith(("references/", "scripts/")))
    files["SHA256SUMS"] = manifest
    entry = read(HERE / "common.md").replace("@NAME@", name)
    files["SKILL.md"] += "\n" + replace_once(entry, "@MANIFEST@", digest(manifest))
    return name, files


def build(output):
    output.mkdir(parents=True, exist_ok=False)
    checksums = []
    for edition in EDITIONS:
        name, files = render(edition)
        archive = output / f"{name}.zip"
        with ZipFile(archive, "x") as package:
            for path, content in sorted(files.items()):
                dest = output / name / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                data = content.encode()
                dest.write_bytes(data)
                info = ZipInfo(f"{name}/{path}")
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                package.writestr(info, data, compress_type=ZIP_DEFLATED)
        checksums.append(f"{sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n")
    (output / "SHA256SUMS").write_text("".join(checksums), encoding="utf-8")
    guide = read(HERE / "分发说明.md")
    for key, version in (("STABLE", STABLE), ("BETA", BETA), ("DEV", DEV)):
        guide = replace_once(guide, f"@{key}@", version)
    (output / "分发说明.md").write_text(guide, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
