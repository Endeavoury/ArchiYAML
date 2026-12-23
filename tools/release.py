"""Validate release versions and assemble portable client packages."""

import argparse
import json
import re
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import yaml


def release_version(tag=None):
    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    if not re.fullmatch(
        r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}(?:-rc\.[1-9]\d*)?", version
    ):
        raise ValueError("Expected MAJOR.MINOR.PATCH with optional -rc.N suffix")
    if tag is not None and tag != f"v{version}":
        raise ValueError(f"Expected tag v{version}, got {tag}")
    chart = yaml.safe_load(Path("charts/archiyaml/Chart.yaml").read_text())
    if not chart["version"] == chart["appVersion"] == version:
        raise ValueError("Align Helm version and appVersion with pyproject.toml")
    return version


def package_skills(output, version):
    output.mkdir(parents=True, exist_ok=True)
    endpoint = "http://127.0.0.1:8000/mcp"
    for client, folder in (("codex", ".agents"), ("claude", ".claude")):
        path = output / f"archiyaml-{client}-skills-{version}.zip"
        with ZipFile(path, "w", ZIP_DEFLATED) as archive:
            for name in ("archiyaml", "archiyaml-context"):
                src = Path("src/skill") / name
                dest = f"{folder}/skills/{name}"
                archive.write("LICENSE.md", f"{dest}/LICENSE")
                text = (src / "SKILL.md").read_text()
                if name == "archiyaml":
                    text = text.replace(".agents/skills/archiyaml", dest)
                    archive.write(
                        src / "scripts/create.py", f"{dest}/scripts/create.py"
                    )
                    archive.write(
                        "src/contract/model.schema.json", f"{dest}/model.schema.json"
                    )
                archive.writestr(f"{dest}/SKILL.md", text)
                if client == "codex":
                    archive.write(
                        src / "agents/openai.yaml", f"{dest}/agents/openai.yaml"
                    )
            if client == "codex":
                archive.writestr(
                    "archiyaml-mcp.example.toml",
                    f'[mcp_servers.archiyaml]\nurl = "{endpoint}"\n',
                )
            else:
                server = {"type": "http", "url": endpoint}
                archive.writestr(
                    "archiyaml-mcp.example.json",
                    json.dumps({"mcpServers": {"archiyaml": server}}, indent=2) + "\n",
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    version = release_version(args.tag)
    if args.output:
        package_skills(args.output, version)
    print(version)
