import json

import pytest

from archiyaml import load, resolve_view, validate
from archiyaml.cli import main
from archiyaml.scanner import scan


def write(root, path, text):
    file = root / path
    file.parent.mkdir(exist_ok=True, parents=True)
    file.write_text(text)


def test_scan_monorepo(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    for path, text in {
        "api/api.csproj": r'<Project><ItemGroup><ProjectReference Include="..\lib\lib.fsproj"/><PackageReference Include="Dapper"/></ItemGroup></Project>',
        "lib/lib.fsproj": "<Project/>",
        "web/package.json": '{"name":"web","dependencies":{"react":"18","shared":"workspace:*"}}',
        "shared/package.json": '{"name":"shared"}',
        "portal/angular.json": "{}",
        "portal/package.json": '{"name":"portal","dependencies":{"@angular/core":"19","shared":"*"}}',
        "job/pyproject.toml": '[project]\nname="worker"\ndependencies=["my_lib>=2"]',
        "job/requirements.txt": "httpx[http2]==1\n--index-url https://secret.example",
        "util/pyproject.toml": '[project]\nname="my-lib"',
        "orders/pom.xml": '<project xmlns="maven"><groupId>x</groupId><artifactId>orders</artifactId><dependencies><dependency><groupId>x</groupId><artifactId>cart</artifactId></dependency></dependencies></project>',
        "cart/pom.xml": "<project><groupId>x</groupId><artifactId>cart</artifactId></project>",
        "cli/go.mod": "module example/cli\nrequire (\n example/core v1.0.0\n x/unused v1.0.0 // indirect\n)",
        "core/go.mod": "module example/core",
        "node_modules/bad/package.json": "{",
        "target/pom.xml": "<",
        ".venv/setup.py": "raise Exception",
    }.items():
        write(tmp_path, path, text)
    assert main(["scan", "--dry-run"]) == 0
    data = capsys.readouterr().out
    assert "secret.example" not in data and "unused" not in data
    assert not (tmp_path / "architecture").exists()
    model = json.loads(data)
    assert model == scan(tmp_path)
    assert main(["scan"]) == 0
    saved = load(tmp_path / "architecture/architecture.yaml")
    assert not validate(saved, strict=True)["errors"]
    for view in ["application", "technology", "overview"]:
        assert resolve_view(saved, view) == resolve_view(model, view)
    names = {e["id"]: e["name"] for e in model["elements"]}
    assert {
        ".NET",
        "React",
        "Angular",
        "Node.js",
        "Python",
        "JVM",
        "Go toolchain",
    } <= set(names.values())
    links = {
        (names[r["source"]], names[r["target"]])
        for r in model["relationships"]
        if r["type"] == "Serving"
    }
    assert {
        ("lib", "api"),
        ("Dapper", "api"),
        ("shared", "web"),
        ("shared", "portal"),
        ("my-lib", "worker"),
        ("httpx", "worker"),
        ("x:cart", "x:orders"),
        ("example/core", "example/cli"),
        ("React support", "web"),
    } <= links
    assert main(["scan"]) == 1
    assert load(tmp_path / "architecture/architecture.yaml") == saved
    assert all(
        not e["id"].startswith("dependency-") for e in scan(tmp_path, True)["elements"]
    )


@pytest.mark.parametrize(
    "filename,platform",
    [
        ("App.java", "JVM"),
        ("app.tsx", "React"),
        ("main.go", "Go toolchain"),
        ("app.py", "Python"),
        ("main.cs", ".NET"),
        ("index.js", "Node.js"),
        ("angular.json", "Angular"),
    ],
)
def test_scan_source(tmp_path, filename, platform):
    write(tmp_path, filename, "{}")
    assert platform in {e["name"] for e in scan(tmp_path)["elements"]}


def test_scan_gradle(tmp_path):
    write(
        tmp_path,
        "a/build.gradle.kts",
        'implementation(project(":b"))\napi("org:lib:1")',
    )
    write(tmp_path, "b/build.gradle", "")
    model = scan(tmp_path)
    assert len(model["views"][0]["edges"]) == 2


def test_scan_invalid(tmp_path, capsys):
    source = tmp_path / "source"
    source.mkdir()
    dest = tmp_path / "output"
    args = ["scan", str(source), "-o", str(dest)]
    write(tmp_path, "other/package.json", "{}")
    (source / "outside").symlink_to(tmp_path / "other", target_is_directory=True)
    (source / "package.json").symlink_to(tmp_path / "other/package.json")
    assert main(args) == 1
    write(source, "pom.xml", "<!DOCTYPE test><x/>")
    assert main(args) == 1
    assert "pom.xml" in capsys.readouterr().err
    assert not dest.exists()
