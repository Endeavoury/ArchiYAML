import json
import subprocess
from pathlib import Path

from archiyaml.cli import main


def test_index_and_semantic_diff(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "local"))

    def git(*args):
        return subprocess.run(["git", *args], capture_output=True, check=True)

    git("init")
    assert main(["init", "--template", "azure"]) == 0
    git("add", "architecture.yaml", "elements")
    git(
        "-c",
        "user.name=Review",
        "-c",
        "user.email=review@example.org",
        "commit",
        "-m",
        "Initial architecture",
    )
    assert main(["git", "install-hooks"]) == 0
    assert main(["git", "install-hooks"]) == 1
    assert main(["blame", "runtime"]) == 0
    assert "Review" in capsys.readouterr().out
    assert main(["set", "runtime", "title", "New host"]) == 0
    capsys.readouterr()
    assert main(["diff", "HEAD", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["after"] == "New host"
    assert main(["changes", "--since", "HEAD"]) == 0
    assert "rename" in capsys.readouterr().out
    path = Path("architecture.yaml")
    good = path.read_bytes()
    path.write_text("invalid: [")
    assert main(["git", "check-index"]) == 0
    git("add", "architecture.yaml")
    path.write_bytes(good)
    assert main(["git", "check-index"]) == 1


def test_quality_report(tmp_path, capsys):
    policy = tmp_path / "policy.yaml"
    policy.write_text(
        "apiVersion: archiyaml/v1\nkind: Policy\nspec:\n  rules:\n    - {id: names, severity: error, appliesTo: ApplicationService, required: [properties.sla]}\n"
    )
    args = ["--file", "tests/fixtures/orders.yaml"]
    assert main(["score", "--format", "json", *args]) == 0
    result = json.loads(capsys.readouterr().out)
    assert 0 < result["score"] < 100 and len(result["categories"]) == 5
    assert main(["report", "--format", "html", *args]) == 0
    assert "<!doctype html>" in capsys.readouterr().out
    assert main(["policy", "validate", "--policy", str(policy), *args]) == 1
    assert "names" in capsys.readouterr().out
