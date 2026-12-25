"""Offline checks for the Markdown guides shipped with the source tree."""

import json
import re
import shlex
import subprocess
from functools import cache
from pathlib import Path
from urllib.parse import unquote

from archiyaml.cli import command_parser, main
from archiyaml.commands import normalize
from tools.release import release_version


@cache
def documents():
    names = subprocess.check_output(["git", "ls-files", "-z", "*.md"], text=True)
    return {
        Path(name): Path(name).read_text(encoding="utf-8")
        for name in names.split("\0")
        if name
    }


@cache
def headings(path):
    text = path.read_text(encoding="utf-8")
    result = set()
    for title in re.findall(r"^#+ (.+)$", text, re.MULTILINE):
        label = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", title.lower())
        result.add(re.sub(r"[^\w -]", "", label).replace(" ", "-"))
    return result


def test_relative_links():
    broken = []
    for path, text in documents().items():
        for number, line in enumerate(text.splitlines(), 1):
            for url in re.findall(r"\]\(([^)\s]+)\)", line):
                if ":" in url or url.startswith("//"):
                    continue
                target, _, fragment = unquote(url).partition("#")
                dest = (path.parent / target if target else path).resolve()
                if not dest.exists() or (
                    fragment and dest.suffix == ".md" and fragment not in headings(dest)
                ):
                    broken.append(f"{path}:{number} {url}")
    assert not broken, "\n".join(broken)


def test_cli_examples_parse():
    parser = command_parser()
    for path, text in documents().items():
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith("archiyaml "):
                args = shlex.split(line.split(" >")[0].split(" |")[0])
                try:
                    parser.parse_args(normalize(args[1:]))
                except SystemExit as error:
                    assert error.code == 0, f"{path}:{number} {line}"


def test_command_reference():
    contract = json.loads(Path("docs/contracts.json").read_text())["cli"]
    rows = re.findall(
        r"^\| `([\w-]+)` \| [^|]+ \| ([^|]+) \|$",
        Path("docs/commands.md").read_text(),
        re.MULTILINE,
    )
    assert sorted(name for name, _ in rows) == sorted(contract)
    for name, options in rows:
        expected = [
            "/".join(arg)
            for arg in contract[name]
            if arg[0].startswith("-") and "-h" not in arg
        ]
        assert re.findall(r"`([^`]+)`", options) == expected, name


def test_scanner_walkthrough(tmp_path, monkeypatch, capsys):
    guide = Path("docs/scanner.md").read_text()
    files = re.findall(
        r"^### `([\w./-]+)`\n\n```\w+\n(.*?)```", guide, re.MULTILINE | re.DOTALL
    )
    assert {name for name, _ in files} == {
        "Orders/requirements.txt",
        "Orders/main.py",
        "web/package.json",
        "web/cart.jsx",
    }
    for name, body in files:
        dest = tmp_path / name
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(body)
    monkeypatch.chdir(tmp_path)
    assert main(["scan"]) == 0
    assert main(["validate", "architecture.yaml", "--strict"]) == 0
    capsys.readouterr()
    assert (
        main(["diagram", "--file", "architecture.yaml", "--viewpoint", "application"])
        == 0
    )
    assert (
        capsys.readouterr().out.strip()
        == guide.split("```mermaid\n")[1].split("```")[0].strip()
    )


def test_release_documentation():
    version = release_version()
    vscode = Path("src/vscode")
    manifest = json.loads((vscode / "package.json").read_text())
    lock = json.loads((vscode / "package-lock.json").read_text())
    assert (
        manifest["version"]
        == lock["version"]
        == lock["packages"][""]["version"]
        == version
    )
    if "-rc." not in version:
        for page in ("installation", "releases"):
            assert f"/releases/tag/v{version})" in Path(f"docs/{page}.md").read_text()
