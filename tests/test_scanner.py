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
    assert main(["scan", "--packages", "--dry-run"]) == 0
    data = capsys.readouterr().out
    assert "secret.example" not in data and "unused" not in data
    assert not (tmp_path / "architecture.yaml").exists()
    assert not (tmp_path / "elements").exists()
    model = json.loads(data)
    assert model == scan(tmp_path, include_packages=True)
    assert main(["scan", "--packages"]) == 0
    saved = load(tmp_path / "architecture.yaml")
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
    assert main(["scan", "--packages"]) == 1
    assert load(tmp_path / "architecture.yaml") == saved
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
    model = scan(tmp_path, include_packages=True)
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


def links(model):
    names = {e["id"]: e["name"] for e in model["elements"]}
    return {
        (names[r["source"]], r["type"], names[r["target"]])
        for r in model["relationships"]
    }


def test_application_structure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    write(
        tmp_path,
        "backend/Orders.csproj",
        '<Project><PackageReference Include="Dapper"/></Project>',
    )
    write(
        tmp_path,
        "backend/OrdersController.cs",
        """
    [Route("api/[controller]")]
    public class OrdersController : ControllerBase {
        [HttpGet("{id:int}")]
        public ActionResult<OrderDto> Get(int id) { }
        [HttpPost]
        public IActionResult Create(Order input) { }
    }""",
    )
    write(
        tmp_path,
        "backend/Billing.cs",
        "public class BillingWorker : BackgroundService { void Process(InvoiceMessage message) {} }",
    )
    write(
        tmp_path,
        "web/package.json",
        '{"name":"storefront","dependencies":{"react":"18","axios":"1"}}',
    )
    write(tmp_path, "web/app.tsx", "fetch(`/api/orders/${id}?token=private`)")
    write(tmp_path, "unused/package.json", '{"name":"unused"}')
    assert main(["scan"]) == 0
    model = load(tmp_path / "architecture.yaml")
    assert not validate(model, strict=True)["errors"]
    view = model["views"][0]
    assert view["viewpoint"] == "Application Structure"
    assert {e["type"] for e in model["elements"] if e["group"] == "application"} == {
        "ApplicationComponent",
        "ApplicationInterface",
        "ApplicationService",
        "ApplicationFunction",
        "DataObject",
    }
    assert not any(
        word in json.dumps(model) for word in ("Dapper", "axios", "private", "unused")
    )
    assert {
        ("Orders", "Composition", "Orders HTTP API"),
        ("Orders HTTP API", "Assignment", "Orders service"),
        ("Orders", "Assignment", "Manage orders"),
        ("Manage orders", "Realization", "Orders service"),
        ("Manage orders", "Access", "OrderDto"),
        ("Orders service", "Serving", "storefront"),
        ("storefront", "Assignment", "Present orders"),
        ("Orders workers", "Assignment", "Process billing jobs"),
        ("Process billing jobs", "Access", "InvoiceMessage"),
    } <= links(model)


@pytest.mark.parametrize(
    "manifest,content,source,code,data",
    [
        (
            "pom.xml",
            "<project/>",
            "Controller.java",
            '@RequestMapping("/api") class C { @GetMapping("/orders") public ResponseEntity<List<OrderDto>> list() {} }',
            "OrderDto",
        ),
        (
            "go.mod",
            "module orders",
            "main.go",
            'http.HandleFunc("GET /api/orders", list)',
            "Orders",
        ),
        (
            "requirements.txt",
            "fastapi",
            "main.py",
            '@app.get("/api/orders", response_model=list[OrderResponse])\ndef orders(): pass',
            "OrderResponse",
        ),
        ("package.json", "{}", "server.js", 'app.get("/api/orders", list)', "Orders"),
        (
            "Orders.csproj",
            "<Project/>",
            "Program.cs",
            'app.MapGet("/api/orders", ListOrders);',
            "Orders",
        ),
    ],
)
def test_clients(tmp_path, manifest, content, source, code, data):
    write(tmp_path, "api/" + manifest, content)
    write(tmp_path, "api/" + source, code)
    write(tmp_path, "ui/angular.json", "{}")
    write(tmp_path, "ui/app.ts", "this.http.get<Order[]>('/api/orders')")
    write(tmp_path, "ui/tests/fixture.ts", "app.post('/api/fake', create)")
    model = scan(tmp_path)
    assert ("Orders service", "Serving", "ui") in links(model)
    assert ("Retrieve orders", "Access", data) in links(model)
    assert "fake" not in json.dumps(model)


def test_compact_ambiguous_routes(tmp_path):
    for name in ("alpha", "beta"):
        write(tmp_path, name + "/package.json", "{}")
        write(
            tmp_path,
            name + "/server.js",
            "\n".join(f'app.get("/api/items{i}", handler)' for i in range(300)),
        )
    write(tmp_path, "client/package.json", '{"dependencies":{"react":"18"}}')
    write(tmp_path, "client/app.tsx", "axios.get('/api/items99')")
    model = scan(tmp_path)
    assert len(model["views"][0]["nodes"]) <= 26
    assert not any(
        dst == "client" and src.endswith("service") for src, _, dst in links(model)
    )
    assert not validate(model, strict=True)["errors"]


def test_focus_on_connected_systems(tmp_path):
    for i in range(50):
        write(tmp_path, f"api{i}/package.json", "{}")
        write(tmp_path, f"api{i}/index.js", f'app.get("/api/orders{i}", handler)')
    write(tmp_path, "web/package.json", '{"dependencies":{"react":"18"}}')
    write(tmp_path, "web/app.tsx", "fetch('/api/orders49')")
    model = scan(tmp_path)
    assert ("Orders49 service", "Serving", "web") in links(model)
    assert len(model["views"][0]["nodes"]) <= 41
    assert any(e["name"] == "43 additional applications" for e in model["elements"])


def test_matching_worker_and_ui(tmp_path):
    write(tmp_path, "orders/requirements.txt", "celery")
    write(
        tmp_path,
        "orders/tasks.py",
        "@shared_task\ndef deliver_order(message: OrderEvent): pass",
    )
    write(tmp_path, "api/go.mod", "module example/api")
    write(tmp_path, "api/server.go", 'http.HandleFunc("POST /api/orders", create)')
    write(tmp_path, "web/package.json", '{"dependencies":{"react":"18"}}')
    write(tmp_path, "web/app.tsx", "fetch('/api/orders')")
    model = scan(tmp_path)
    assert ("Deliver order", "Access", "OrderEvent") in links(model)
    assert ("Orders service", "Serving", "web") not in links(model)


def test_scan_defaults_to_source_root(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    write(tmp_path, "service/main.py", '@app.get("/orders")')
    assert main(["scan", "service"]) == 0
    assert (tmp_path / "service/elements").is_dir()
    assert not (tmp_path / "architecture.yaml").exists()
    assert not (tmp_path / "service/architecture").exists()
    manifest = tmp_path / "service/architecture.yaml"
    assert main(["scan", "service", "-o", "separate"]) == 0
    assert load(manifest) == load(tmp_path / "separate/architecture.yaml")
    monkeypatch.chdir(tmp_path / "service")
    assert main(["validate", "--strict"]) == 0


@pytest.mark.parametrize("existing", ["architecture.yaml", "elements/custom.yaml"])
def test_scan_protects_existing_root_files(tmp_path, existing):
    write(tmp_path, "main.py", "pass")
    write(tmp_path, existing, "user edits")
    before = list(tmp_path.iterdir())
    assert main(["scan", str(tmp_path)]) == 1
    assert set(tmp_path.iterdir()) == set(before)
    assert (tmp_path / existing).read_text() == "user edits"
