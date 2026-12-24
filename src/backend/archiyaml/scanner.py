"""Offline project discovery and generation of editable ArchiYAML views."""

import hashlib
import json
import os
import re
import tomllib
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from . import structure
from .scaffold import check, create

IGNORE = {
    "node_modules",
    "vendor",
    "target",
    "bin",
    "obj",
    "dist",
    "build",
    "coverage",
    "venv",
    "__pycache__",
    "out",
}
DOTNET = {".csproj", ".fsproj", ".vbproj"}
MANIFESTS = {
    "package.json",
    "angular.json",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "go.mod",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "setup.cfg",
}
SOURCES = {
    ".cs": ".NET",
    ".fs": ".NET",
    ".vb": ".NET",
    ".java": "Java",
    ".go": "Go",
    ".py": "Python",
    ".js": "Node.js",
    ".ts": "Node.js",
    ".mjs": "Node.js",
    ".cjs": "Node.js",
    ".tsx": "React",
    ".jsx": "React",
}
# A build toolchain does not necessarily describe the production runtime.
PLATFORMS = {
    ".NET": ".NET",
    "Java": "JVM",
    "Go": "Go toolchain",
    "Python": "Python",
    "Node.js": "Node.js",
    "React": "React",
    "Angular": "Angular",
}


@dataclass
class Project:
    path: Path
    ecosystem: str
    name: str
    platforms: set[str] = field(default_factory=set)
    dependencies: set[str] = field(default_factory=set)
    references: set[Path] = field(default_factory=set)

    def __post_init__(self):
        if not self.platforms:
            self.platforms.add(self.ecosystem)


def read(path):
    with path.open("rb") as stream:
        data = stream.read(2_000_001)
    if len(data) > 2_000_000:
        raise ValueError(f"{path.name} exceeds the 2 MB scan limit")
    return data.decode("utf-8-sig")


def python_packages(lines):
    for line in lines:
        match = re.match(r"\s*([\w.-]+)(?=\s|[<>=!~;\[]|$)", line)
        if match and not match[1].startswith(("-", ".")):
            yield match[1]


def javascript(path, files):
    name = path.parent.name
    data = json.loads(read(path)) if path.name == "package.json" else {}
    deps = set(data.get("dependencies", {})) | set(data.get("peerDependencies", {}))
    packages = deps | set(data.get("devDependencies", {}))
    platforms = set()
    if packages & {"react", "react-dom", "react-native"}:
        platforms.add("React")
    if "@angular/core" in packages or "angular.json" in files:
        platforms.add("Angular")
    return Project(path, "Node.js", data.get("name") or name, platforms, deps)


def go(path):
    name = path.parent.name
    project = Project(path, "Go", name)
    block = False
    for line in read(path).splitlines():
        if "// indirect" in line:
            continue
        words = line.partition("//")[0].split()
        if words[:1] == ["module"] and len(words) > 1:
            project.name = words[1].strip('"')
        elif words == ["require", "("]:
            block = True
        elif words == [")"]:
            block = False
        elif words[:1] == ["require"] and len(words) > 1:
            project.dependencies.add(words[1].strip('"'))
        elif block and words:
            project.dependencies.add(words[0].strip('"'))
    return project


def gradle(path):
    name = path.parent.name
    text = read(path)
    deps = re.findall(
        r"""(?m)^\s*(?:implementation|api|runtimeOnly)\s*\(?\s*["']([^"':]+:[^"':]+)""",
        text,
    )
    modules = re.findall(
        r"""(?m)^\s*(?:implementation|api)\s*\(?\s*project\s*\(\s*["']:([^"']+)""",
        text,
    )
    return Project(
        path,
        "Java",
        name,
        dependencies=set(deps + [m.split(":")[-1] for m in modules]),
    )


def xml_project(path):
    name = path.parent.name
    text = read(path)
    if "<!DOCTYPE" in text:
        raise ValueError("XML document types are unsupported")
    root = ET.fromstring(text)
    for node in root.iter():
        node.tag = node.tag.split("}")[-1]
    if path.name == "pom.xml":
        group = root.findtext("groupId") or root.findtext("parent/groupId", "")
        artifact = root.findtext("artifactId") or name
        project = Project(path, "Java", f"{group}:{artifact}" if group else artifact)
        for dep in root.findall("dependencies/dependency"):
            if dep.findtext("scope") != "test" and dep.findtext("artifactId"):
                dep_group = dep.findtext("groupId", "").replace(
                    "${project.groupId}",
                    group,
                )
                project.dependencies.add(
                    f"{dep_group}:{dep.findtext('artifactId')}".lstrip(":")
                )
        return project
    project = Project(path, ".NET", root.findtext(".//AssemblyName") or path.stem)
    for ref in root.iter("ProjectReference"):
        if ref.get("Include"):
            project.references.add(
                Path(
                    os.path.normpath(
                        path.parent / ref.get("Include").replace("\\", "/")
                    )
                )
            )
    project.dependencies.update(
        r.get("Include") for r in root.iter("PackageReference") if r.get("Include")
    )
    return project


def python_project(path, files):
    name = path.parent.name
    project = Project(path, "Python", name)
    if path.name == "pyproject.toml":
        data = tomllib.loads(read(path))
        poetry = data.get("tool", {}).get("poetry", {})
        meta = data.get("project", {})
        project.name = meta.get("name") or poetry.get("name") or name
        project.dependencies.update(python_packages(meta.get("dependencies", [])))
        project.dependencies.update(set(poetry.get("dependencies", {})) - {"python"})
    if "requirements.txt" in files:
        project.dependencies.update(
            python_packages(read(path.parent / "requirements.txt").splitlines())
        )
    return project


def parse(path, files):
    if path.name in {"package.json", "angular.json"}:
        return javascript(path, files)
    if path.name == "go.mod":
        return go(path)
    if path.name.startswith("build.gradle"):
        return gradle(path)
    if path.name == "pom.xml" or path.suffix in DOTNET:
        return xml_project(path)
    return python_project(path, files)


def discover(root, source_files=None):
    if not root.is_dir():
        raise ValueError(f"Expected a project directory at {root}")
    projects = []
    sources = {}

    def fail(error):
        raise error

    for folder, dirs, names in os.walk(root, onerror=fail):
        base = Path(folder)
        dirs[:] = sorted(
            d
            for d in dirs
            if not d.startswith(".") and d not in IGNORE and not (base / d).is_symlink()
        )
        files = {
            n
            for n in names
            if (n in MANIFESTS or Path(n).suffix in DOTNET)
            and not (base / n).is_symlink()
            and (base / n).is_file()
        }
        manifests = files.copy()
        for group in (
            ("package.json", "angular.json"),
            ("pyproject.toml", "requirements.txt", "setup.cfg", "setup.py"),
        ):
            present = [n for n in group if n in files]
            manifests.difference_update(present[1:])
        for filename in sorted(manifests):
            path = base / filename
            try:
                project = parse(path, files)
                if (
                    not isinstance(project.name, str)
                    or not project.name.strip()
                    or not all(isinstance(d, str) for d in project.dependencies)
                ):
                    raise ValueError("Expected a project name")
                projects.append(project)
            except (
                ValueError,
                TypeError,
                AttributeError,
                ET.ParseError,
                RecursionError,
            ) as error:
                raise ValueError(
                    f"Cannot scan {path.relative_to(root)} ({type(error).__name__})"
                ) from error
        for n in sorted(names):
            kind = SOURCES.get(Path(n).suffix)
            if kind and not (base / n).is_symlink() and (base / n).is_file():
                sources.setdefault(kind, base / n)
                if source_files is not None and not structure.excluded(
                    (base / n).relative_to(root)
                ):
                    source_files.append((base / n, kind))
    if not projects:
        if "React" in sources:
            sources.pop("Node.js", None)
        projects = [
            Project(path, kind, root.name) for kind, path in sorted(sources.items())
        ]
    if not projects:
        raise ValueError("No supported project manifests or source files found")
    return projects


def identifier(prefix, key):
    slug = re.sub("[^a-z0-9]+", "-", key.lower()).strip("-")[:44]
    return f"{prefix}-{slug}-{hashlib.sha256(key.encode()).hexdigest()[:10]}"


def package_key(ecosystem, name):
    if ecosystem == "Python":
        name = re.sub("[-_.]+", "-", name.lower())
    if ecosystem == ".NET":
        name = name.lower()
    return ecosystem, name


def scan(root, local_only=False, *, include_packages=False):
    root = root.resolve()
    source_files = []
    inventory = include_packages or local_only
    projects = discover(root, None if inventory else source_files)
    if not inventory:
        signals = structure.evidence(root, projects, source_files, read, SOURCES)
        connections = structure.connections(signals)
        projects, hidden = structure.focus(projects, signals, connections)
    elements = {}
    relations = {}

    def add(ref, kind, name, description):
        group = (
            "application"
            if kind.startswith("Application") or kind == "DataObject"
            else "technology"
        )
        elements[ref] = {
            "id": ref,
            "group": group,
            "type": kind,
            "name": name,
            "description": description,
        }

    def link(kind, src, dst):
        if src != dst:
            ref = identifier("rel", f"{src}-{kind}-{dst}")
            relations[ref] = {"id": ref, "type": kind, "source": src, "target": dst}

    packages = defaultdict(list)
    paths = {}
    for p in projects:
        origin = p.path.relative_to(root).as_posix()
        ref = identifier("app", origin)
        paths[p.path] = ref
        packages[package_key(p.ecosystem, p.name)].append(ref)
        add(
            ref,
            "ApplicationComponent",
            p.name,
            f"{', '.join(sorted(p.platforms))} project detected from {origin}",
        )
        for platform in sorted(p.platforms):
            name = PLATFORMS[platform]
            software = identifier("platform", name)
            function = identifier("function", name)
            service = identifier("service", name)
            description = f"Inferred from {platform} project conventions."
            add(software, "SystemSoftware", name, description)
            add(
                function,
                "TechnologyFunction",
                f"Build with {name}" if platform == "Go" else f"Run {name} code",
                description,
            )
            add(service, "TechnologyService", f"{name} support", description)
            link("Assignment", software, function)
            link("Realization", function, service)
            link("Serving", service, ref)

    if not inventory:
        structure.build(projects, paths, signals, connections, identifier, add, link)
        if hidden:
            add(
                "additional-applications",
                "ApplicationComponent",
                f"{len(hidden)} additional applications",
                "Scan a subdirectory for more detail. Includes "
                + ", ".join(p.name for p in hidden[:12]),
            )
    else:
        for p in projects:
            consumer = paths[p.path]
            for path in sorted(p.references):
                if path in paths:
                    link("Serving", paths[path], consumer)
            for dep in sorted(p.dependencies):
                if not re.fullmatch(r"@?[\w./:+-]+", dep) or "://" in dep:
                    continue
                key = package_key(p.ecosystem, dep)
                matches = packages[key]
                if len(matches) == 1:
                    link("Serving", matches[0], consumer)
                elif not local_only and not matches:
                    ref = identifier("dependency", "-".join(key))
                    add(
                        ref,
                        "ApplicationComponent",
                        dep,
                        f"External {p.ecosystem} package dependency",
                    )
                    link("Serving", ref, consumer)

    views = []
    for view, title, level in (
        ("application", "Application layer", "solution"),
        ("technology", "Technology layer", "system"),
        ("overview", "Application and technology", "system"),
    ):
        nodes = {
            k for k, v in elements.items() if view == "overview" or v["group"] == view
        }
        edges = [
            {"ref": k}
            for k, v in relations.items()
            if v["source"] in nodes and v["target"] in nodes
        ]
        views.append(
            {
                "id": view,
                "name": title,
                "metadata": {"labels": {"architecture": level}},
                "nodes": [{"ref": k} for k in sorted(nodes)],
                "edges": edges,
            }
        )
    if not inventory:
        views[0].update(
            name="Application Structure Viewpoint", viewpoint="Application Structure"
        )
    return {
        "format": "architecture/v1",
        "archimate": "3.2",
        "model": {"id": "scanned-project", "name": root.name or "Scanned project"},
        "elements": list(elements.values()),
        "relationships": list(relations.values()),
        "views": views,
    }


def run(args):
    if not args.dry_run and args.output is not None and args.output.exists():
        raise ValueError(
            f"{args.output} already exists. Choose a new directory with --output."
        )
    model = scan(args.source, args.local_only, include_packages=args.packages)
    if args.dry_run:
        check(model, True, "scan")
        print(json.dumps(model, indent=2))
    else:
        manifest = create(
            model, args.output or args.source, True, existing_root=args.output is None
        )
        print(
            f"Created {manifest} with {len(model['elements'])} elements, {len(model['relationships'])} relationships and 3 views."
        )
    return 0
