"""Build and smoke-test one native CLI on the current runner."""

import os
import platform
import subprocess
import sys
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory


def build():
    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    system = platform.system().lower()
    machine = {"amd64": "x86_64", "aarch64": "arm64"}.get(
        platform.machine().lower(), platform.machine().lower()
    )
    name = f"archiyaml-{version}-{system}-{machine}"
    destination = Path("dist/native").resolve()
    exe = destination / (name + (".exe" if system == "windows" else ""))
    with TemporaryDirectory() as tmp:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onefile",
                "--noconfirm",
                "--name",
                name,
                "--distpath",
                str(destination),
                "--workpath",
                tmp,
                "--specpath",
                tmp,
                "--copy-metadata",
                "archiyaml",
                "--collect-data",
                "archiyaml",
                "--collect-data",
                "jsonschema_specifications",
                "--hidden-import",
                "ruamel.yaml",
                "--hidden-import",
                "pygments.lexers.data",
                "tools/standalone.py",
            ],
            check=True,
        )
        assert version in subprocess.check_output(
            [exe, "--version"], cwd=tmp, text=True
        )
        # Exercise the bundled chat module without contacting a provider.
        config = Path(tmp) / "archiyaml"
        config.mkdir()
        (config / "chat.json").write_text(
            '{"provider":"compatible","base":"http://localhost:11434/v1","model":"smoke-test"}',
            encoding="utf-8",
        )
        subprocess.run(
            [exe, "chat"],
            input="/quit\n",
            text=True,
            cwd=tmp,
            env={**os.environ, "XDG_CONFIG_HOME": tmp},
            check=True,
        )
        for args in (
            ["init", "--template", "microservices"],
            ["validate", "--strict"],
            ["diagram"],
            ["score"],
        ):
            subprocess.run([exe, *args], check=True, cwd=tmp)


if __name__ == "__main__":
    build()
