import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from zipfile import ZipFile

import pytest
import yaml

from tools.release import package_skills, release_version


def test_release_has_security_status():
    version = release_version()
    policy = Path("SECURITY.md").read_text()
    table = policy.split("## Security status by release", 1)[1].split("\n## ", 1)[0]
    link = (
        f"[{version}](https://github.com/Endeavoury/ArchiYAML/releases/tag/v{version})"
    )
    assert any(line.startswith(f"| {link} |") for line in table.splitlines())


def test_tag_must_match_package_and_chart(tmp_path, monkeypatch):
    version = release_version()
    assert release_version("v" + version) == version
    for invalid in [version, "v" + version + "-rc1", "v" + version + ".0", "latest"]:
        with pytest.raises(ValueError):
            release_version(invalid)
    shutil.copy("pyproject.toml", tmp_path)
    shutil.copytree("charts", tmp_path / "charts")
    monkeypatch.chdir(tmp_path)
    chart = Path("charts/archiyaml/Chart.yaml")
    chart.write_text(chart.read_text().replace(version, "9.9.9-dev"))
    with pytest.raises(ValueError, match="Align Helm"):
        release_version()


@pytest.mark.parametrize(
    ("client", "folder"), [("codex", ".agents"), ("claude", ".claude")]
)
def test_installed_skills(client, folder, tmp_path):
    version = release_version()
    package_skills(tmp_path, version)
    with ZipFile(tmp_path / f"archiyaml-{client}-skills-{version}.zip") as archive:
        archive.extractall(tmp_path)
    root = tmp_path / folder / "skills"
    for name in ("archiyaml", "archiyaml-context"):
        assert (root / name / "LICENSE").read_bytes() == Path("LICENSE.md").read_bytes()
        body = (root / name / "SKILL.md").read_text()
        assert yaml.safe_load(body.split("---", 2)[1])["name"] == name
        if client == "codex":
            assert (root / name / "agents/openai.yaml").is_file()
    if client == "codex":
        server = tomllib.loads((tmp_path / "archiyaml-mcp.example.toml").read_text())[
            "mcp_servers"
        ]["archiyaml"]
    else:
        server = json.loads((tmp_path / "archiyaml-mcp.example.json").read_text())[
            "mcpServers"
        ]["archiyaml"]
    assert server["url"] == "http://127.0.0.1:8000/mcp"
    assert (root / "archiyaml/model.schema.json").read_bytes() == Path(
        "src/contract/model.schema.json"
    ).read_bytes()
    subprocess.run(
        [sys.executable, root / "archiyaml/scripts/create.py", "sample", "--strict"],
        input=Path("tests/fixtures/orders.json").read_bytes(),
        cwd=tmp_path,
        check=True,
    )
    assert (tmp_path / "sample/elements/tracking.yaml").is_file()


@pytest.mark.skipif(
    not shutil.which("helm"), reason="Helm is installed in the packaging job"
)
@pytest.mark.parametrize("claim", ["", "architecture"])
def test_helm_services(claim):
    args = ["helm", "template", "demo", "charts/archiyaml"]
    if claim:
        args += ["--set", f"models.existingClaim={claim},models.subPath=projects"]
    output = subprocess.check_output(args, text=True)
    records = {
        (d["kind"], d["metadata"]["name"]): d["spec"]
        for d in yaml.safe_load_all(output)
    }
    for name, port in [("api", 8000), ("web", 8080)]:
        service = records["Service", "demo-" + name]
        deployment = records["Deployment", "demo-" + name]
        assert service["type"] == "ClusterIP"
        assert service["selector"] == deployment["template"]["metadata"]["labels"]
        pod = deployment["template"]["spec"]
        container = pod["containers"][0]
        assert (
            container["ports"][0]["containerPort"]
            == service["ports"][0]["port"]
            == port
        )
        assert (
            container["image"]
            == f"ghcr.io/endeavoury/archiyaml-{name}:{release_version()}"
        )
        assert container["env"][0]["value"] == "demo-api:8000"
        assert container["securityContext"]["readOnlyRootFilesystem"]
        mounts = {m["name"]: m for m in container["volumeMounts"]}
        if name == "web":
            assert "models" not in mounts
            continue
        assert (
            mounts["models"]["readOnly"] and mounts["models"]["mountPath"] == "/models"
        )
        volume = next(v for v in pod["volumes"] if v["name"] == "models")
        if claim:
            assert volume["persistentVolumeClaim"] == {
                "claimName": claim,
                "readOnly": True,
            }
            assert mounts["models"]["subPath"] == "projects"
        else:
            assert "emptyDir" in volume


@pytest.mark.parametrize(("machine", "cpu"), [("arm64", "arm"), ("x86_64", "intel")])
def test_native_installer_manifests(tmp_path, machine, cpu):
    import hashlib
    import tarfile

    from tools.installers import generate

    (tmp_path / "LICENSE").write_text("License")
    for platform in ("linux-x86_64", f"darwin-{machine}"):
        (tmp_path / f"archiyaml-2.5.0-{platform}").write_bytes(b"native")
    with pytest.raises(ValueError):
        generate(tmp_path, "2.5.0")
    (tmp_path / "archiyaml-2.5.0-windows-x86_64.exe").write_bytes(b"test")
    generate(tmp_path, "2.5.0")
    formula = (tmp_path / "archiyaml.rb").read_text()
    assert f"on_macos do\n    on_{cpu} do" in formula
    assert f"archiyaml-2.5.0-darwin-{machine}.tar.gz" in formula
    manifest = yaml.safe_load((tmp_path / "Endeavoury.ArchiYAML.yaml").read_text())
    assert (
        manifest["Installers"][0]["InstallerSha256"]
        == hashlib.sha256(b"test").hexdigest().upper()
    )
    for path in tmp_path.glob("*.tar.gz"):
        assert hashlib.sha256(path.read_bytes()).hexdigest() in formula
        with tarfile.open(path) as archive:
            assert archive.getmember("archiyaml").mode == 0o755
