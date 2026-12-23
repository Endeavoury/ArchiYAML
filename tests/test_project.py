import shutil
from pathlib import Path

import pytest

import archiyaml as api


@pytest.fixture
def project(tmp_path):
    shutil.copytree("tests/fixtures/orders-elements", tmp_path / "orders-elements")
    path = tmp_path / "orders.yaml"
    shutil.copy("tests/fixtures/orders.yaml", path)
    return path


def test_file_reuse_and_style():
    data = api.load("tests/fixtures/enterprise.yaml", view="rollout")
    result = api.resolve_view(data, "rollout")
    node = result["view"]["nodes"][0]
    assert node["ref"] == "tracking" and node["bounds"]["width"] == 140
    assert node["style"] == {"fill": "#bde"}
    assert "style" not in api.get_element(data, "tracking")
    assert result == api.resolve_view(
        api.load("tests/fixtures/enterprise.yaml"), "rollout"
    )


def test_missing(project):
    (project.parent / "orders-elements/tracking.yaml").unlink()
    with pytest.raises(ValueError, match=r"overview.*tracking.yaml"):
        api.load(project)


@pytest.mark.parametrize(
    "filename",
    [
        "../other.yaml",
        "/root.yaml",
        "bad/name.yaml",
        "tracking.yml",
        "tracking",
        "{ref: tracking}",
    ],
)
def test_invalid_filename(project, filename):
    project.write_text(project.read_text().replace("tracking.yaml", filename))
    with pytest.raises(ValueError, match="nodes"):
        api.load(project)


def test_file_identity(project):
    path = project.parent / "orders-elements/tracking.yaml"
    path.write_text(path.read_text().replace("id: tracking", "id: renamed"))
    with pytest.raises(ValueError, match="renamed.*tracking"):
        api.load(project)
    path.write_text("- id: tracking")
    with pytest.raises(ValueError, match="tracking.yaml"):
        api.load(project)


def test_symlinks(project):
    path = project.parent / "orders-elements/tracking.yaml"
    path.unlink()
    path.symlink_to(project)
    with pytest.raises(ValueError, match="symlinks"):
        api.load(project)
    project.write_text(project.read_text().replace("orders-elements", "linked"))
    (project.parent / "linked").symlink_to(path.parent)
    with pytest.raises(ValueError, match="symlinks"):
        api.load(project)


def test_unused_file(project):
    shutil.copy(
        "src/contract/templates/motivation/Goal.yaml",
        project.parent / "orders-elements/goal.yaml",
    )
    assert api.get_element(api.load(project), "goal")["type"] == "Goal"
    assert len(api.load(project, view="overview")["elements"]) == 2


def test_inline_compatibility(tmp_path):
    # Self-contained v1 exports can still be read without any project files.
    path = tmp_path / "legacy.yaml"
    path.write_text(Path("tests/fixtures/orders.json").read_text())
    assert api.load(path) == api.load("tests/fixtures/orders.yaml")
