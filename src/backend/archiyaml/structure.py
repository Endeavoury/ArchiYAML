"""Summarize source-level responsibilities without executing project code."""

import re
from collections import defaultdict
from dataclasses import dataclass, field

# Keep one interface per boundary and at most three responsibility groups.
MAX_GROUPS = 3
VERBS = "get|post|put|patch|delete"
LITERAL = r"""["'`]([^"'`\n]{0,300})["'`]"""
ROUTES = re.compile(
    rf"""(?:@\w+\.(?P<decorator>{VERBS}|route)
    |\b(?:app|router|server|fastify|r|e|mux|group|api|endpoints)\.(?:Map)?(?P<route>{VERBS}|HandleFunc|Handle)
    |\bhttp\.(?P<go>HandleFunc|Handle))
    \s*\(\s*{LITERAL}""",
    re.IGNORECASE | re.VERBOSE,
)
ANNOTATION = re.compile(
    rf"""(?:\[Http|@)({VERBS})(?:Mapping)?\b(?:\s*\(\s*(?:(?:value|path)\s*=\s*)?{LITERAL})?""",
    re.IGNORECASE,
)
CLIENT = re.compile(
    rf"""\b(?:(fetch|request)|(?:axios|http(?:Client)?|client|requests|api)\.({VERBS})(?:Async)?)
    (?:<[^;()\n]{{1,120}}>)?\s*\(\s*{LITERAL}""",
    re.IGNORECASE | re.VERBOSE,
)
WORKER = re.compile(
    r"""\bclass\s+(\w+(?:Worker|Consumer|Job))\b|
    \bclass\s+(\w+)\s*:\s*(?:BackgroundService|IHostedService|IConsumer)\b|
    @(?:\w+\.)?(?:shared_task|task|celery_task)(?:\([^\n]*\))?\s+(?:async\s+)?def\s+(\w+)|
    @(?:Scheduled|KafkaListener|RabbitListener|SqsListener)\b[^\n]*?\)?\s+(?:public\s+|private\s+)?\w+\s+(\w+)\s*\(|
    \b(?:new\s+Worker|queue\.process|channel\.consume)\s*\(\s*["']([\w.-]+)|
    \bfunc\s+(\w*(?:Worker|Consumer|Job))\s*\(""",
    re.VERBOSE,
)
SKIP = {
    "health",
    "healthz",
    "ready",
    "metrics",
    "swagger",
    "openapi.json",
    "docs",
    "actuator",
    "ping",
}
PARAM = re.compile(r"\$?\{[^}]*\}|<[^>]*>|:[\w]+")
DTO = re.compile(
    r"\b([A-Z]\w*(?:Dto|DTO|Response|Result|ViewModel|Event|Message|Command))\b"
)


def human(name):
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name)
    return re.sub(r"[_./-]+", " ", words).strip().capitalize()


def normalize(path):
    path = re.sub(r"^https?://[^/]+", "", path)
    path = re.sub(r"^\$\{[^}]+\}/", "/", path)
    path = PARAM.sub("{}", path).split("?")[0].split("#")[0]
    return "/" + path.strip("/").lower()


@dataclass
class Evidence:
    routes: dict = field(default_factory=dict)
    calls: set = field(default_factory=set)
    workers: dict = field(default_factory=dict)
    ui: bool = False

    def active(self):
        return (
            self.ui
            or self.workers
            or self.calls
            or any(resource(path) for _, path in self.routes)
        )


def excluded(path):
    return (
        any(
            s.lower()
            in {"test", "tests", "__tests__", "fixtures", "generated", "gh-pages"}
            for s in path.parts
        )
        or path.name.endswith(
            (
                ".min.js",
                ".spec.ts",
                ".test.ts",
                ".test.js",
                "_test.go",
                ".g.cs",
                ".d.ts",
            )
        )
        or path.name.startswith("test_")
    )


def prefix(text):
    match = re.search(
        r"""(?:\[Route|@RequestMapping|@Controller|\.MapGroup|APIRouter)\(\s*(?:(?:path|value|prefix)\s*=\s*)?"""
        + LITERAL,
        text,
    )
    if not match:
        return ""
    controller = re.search(r"class\s+(\w+)Controller\b", text)
    return match[1].replace("[controller]", controller[1] if controller else "{}")


def data_type(signature):
    explicit = re.search(
        r"(?:response_model\s*=|->|ActionResult<|ResponseEntity<)\s*(?:(?:List|IEnumerable|list|Optional)\s*[<\[])?([A-Z]\w+)",
        signature,
    )
    if explicit and explicit[1] not in {
        "Response",
        "Task",
        "List",
        "Object",
        "String",
        "IActionResult",
    }:
        return explicit[1]
    return next(
        (
            m[1]
            for m in DTO.finditer(signature)
            if m[1]
            not in {
                "IActionResult",
                "ActionResult",
                "HttpResponse",
                "HttpRequestMessage",
                "HttpResponseMessage",
            }
        ),
        "",
    )


def inspect_source(info, text, suffix):
    text = re.sub(r"(?m)^[ \t]*(?://|#)[^\n]*", "", text)
    if suffix != ".py":
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    base = prefix(text)
    for match in ROUTES.finditer(text):
        if info.ui and text.startswith("api.", match.start()):
            continue
        method = (match["decorator"] or match["route"] or match["go"]).lower()
        path = match[4]
        if method in {"handlefunc", "handle"}:
            method, _, path = path.partition(" ") if " " in path else ("any", "", path)
        if method == "route":
            methods = re.search(
                r"""methods\s*=\s*\[\s*["'](\w+)""",
                text[match.end() : match.end() + 100],
            )
            method = methods[1] if methods else "get"
        if path.startswith("/") or base:
            route = normalize(base + "/" + path.lstrip("/"))
            info.routes[method.lower(), route] = data_type(
                text[match.end() : match.end() + 180].split("\n\n")[0].split("{")[0]
            )
    if suffix in {".cs", ".java", ".ts"}:
        for match in ANNOTATION.finditer(text):
            path = normalize(base + "/" + (match[2] or "").lstrip("/"))
            signature = text[match.end() : match.end() + 220].split("{")[0]
            info.routes[match[1].lower(), path] = data_type(signature)
    for match in CLIENT.finditer(text):
        if not info.ui and text.startswith("api.", match.start()):
            continue
        if not match[3].startswith(("/", "http://", "https://", "${")):
            continue
        method = match[2]
        if not method:
            option = re.match(
                r"""\s*,\s*\{[^}]{0,150}?method\s*:\s*["'](\w+)""", text[match.end() :]
            )
            method = option[1] if option else "get"
        url = match[3]
        if re.match(r"\s*\+", text[match.end() : match.end() + 20]):
            if not url.endswith("/"):
                continue
            url += "{}"
        info.calls.add((method.lower(), normalize(url)))
    for match in WORKER.finditer(text):
        name = next(g for g in match.groups() if g)
        signature = text[match.end() : match.end() + 300].split("\n\n")[0]
        message = re.search(
            r"(?:IConsumer|ConsumeContext|IRequestHandler)<(\w+)>", signature
        )
        info.workers[name] = message[1] if message else data_type(signature)


def evidence(root, projects, sources, read, extensions):
    owners = defaultdict(list)
    result = {}
    for p in projects:
        folder = (
            root
            if p.path.suffix in extensions and p.path.name != "setup.py"
            else p.path.parent
        )
        owners[folder, "Node.js" if p.ecosystem == "React" else p.ecosystem].append(
            p.path
        )
        result[p.path] = Evidence(ui=bool(p.platforms & {"Angular", "React"}))
    for path, kind in sources:
        lang = "Node.js" if kind == "React" else kind
        for parent in path.parents:
            matches = owners.get((parent, lang))
            if matches or parent == root:
                break
        if not matches or len(matches) != 1:
            continue
        try:
            text = read(path)
        except ValueError:
            continue
        if kind == "React":
            result[matches[0]].ui = True
        inspect_source(result[matches[0]], text, path.suffix)
    return result


def resource(path):
    parts = [
        s for s in path.split("/") if s and not re.fullmatch(r"api|rest|v\d+|\{\}", s)
    ]
    if not parts or parts[0] in SKIP or not re.fullmatch(r"[a-z][\w-]{0,48}", parts[0]):
        return ""
    return parts[0]


def connections(signals):
    """Match before summarizing so hidden APIs cannot make a call look unique."""
    index = defaultdict(list)
    for provider, info in signals.items():
        for method, path in info.routes:
            if resource(path):
                index[method, len(path.split("/")), resource(path)].append(
                    (provider, (method, path))
                )
    links = set()
    for consumer, info in signals.items():
        for method, url in info.calls:
            parts = url.split("/")
            candidates = set()
            for verb in (method, "any"):
                for provider, route in index[verb, len(parts), resource(url)]:
                    if all(
                        a == "{}" or a == b for a, b in zip(route[1].split("/"), parts)
                    ):
                        candidates.add((provider, resource(route[1])))
            if len(candidates) == 1:
                provider, key = candidates.pop()
                if provider != consumer:
                    links.add((provider, key, consumer))
    return sorted(links)


def focus(projects, signals, links):
    """Retain a mix of roles when a large workspace needs summarizing."""
    active = [p for p in projects if signals[p.path].active()] or projects
    if len(active) <= 8:
        return active, []
    counts = defaultdict(int)
    for provider, _, consumer in links:
        counts[provider] += 1
        counts[consumer] += 1
    ranked = sorted(active, key=lambda p: (-counts[p.path], p.path))
    selected = []
    for role in ("ui", "workers", "routes"):
        pick = next((p for p in ranked if getattr(signals[p.path], role)), None)
        if pick and pick not in selected:
            selected.append(pick)
    remaining = [p for p in ranked if p not in selected]
    combined = selected + remaining
    return combined[:8], combined[8:]


def groups(records, limit, preferred=()):
    """Fold a long tail into one capability, retaining all route matches."""
    ordered = sorted(records, key=lambda k: (k not in preferred, -len(records[k]), k))
    if len(ordered) <= limit:
        return [(key, records[key]) for key in ordered]
    return [(key, records[key]) for key in ordered[: limit - 1]] + [
        (None, [item for key in ordered[limit - 1 :] for item in records[key]])
    ]


def operation(methods, subject):
    if methods == {"get"}:
        return f"Retrieve {subject}"
    if methods == {"post"}:
        return f"Submit {subject}"
    if methods == {"delete"}:
        return f"Delete {subject}"
    if methods <= {"put", "patch"}:
        return f"Update {subject}"
    return f"Manage {subject}"


def build(projects, paths, signals, connections, identifier, add, link):
    consumers = defaultdict(set)
    screens = defaultdict(set)
    for provider, key, consumer in connections:
        if provider in paths and consumer in paths:
            consumers[provider, key].add(paths[consumer])
            screens[consumer].add(human(key).lower())
    limit = min(MAX_GROUPS, max(1, 12 // len(projects)))

    def boundary(owner, title, details):
        ref = identifier("interface", owner + title)
        add(ref, "ApplicationInterface", title, details)
        link("Composition", owner, ref)
        return ref

    def capability(owner, interface, key, title, action, details, data=""):
        fn = identifier("function", owner + key)
        service = identifier("api-service", owner + key)
        add(fn, "ApplicationFunction", action, details)
        add(service, "ApplicationService", title, details)
        link("Assignment", owner, fn)
        link("Realization", fn, service)
        link("Assignment", interface, service)
        if data:
            obj = identifier("data", owner + data)
            add(obj, "DataObject", data, details)
            link("Access", fn, obj)
        return service

    for p in projects:
        owner = paths[p.path]
        evidence = signals[p.path]
        resources = defaultdict(list)
        for route in sorted(evidence.routes):
            subject = resource(route[1])
            if subject:
                resources[subject].append(route)
        if resources:
            api = boundary(
                owner, f"{p.name} HTTP API", "Inferred from HTTP route declarations."
            )
            preferred = {k for k in resources if (p.path, k) in consumers}
            for key, routes in groups(resources, limit, preferred):
                subject = (
                    human(key)
                    if key
                    else ("Other resources" if limit > 1 else p.name + " resources")
                )
                types = {evidence.routes[r] for r in routes if evidence.routes[r]}
                data = next(iter(types)) if len(types) == 1 and key else subject
                details = ", ".join(f"{m.upper()} {url}" for m, url in routes[:5])
                if len(routes) > 5:
                    details += f" and {len(routes) - 5} more routes"
                if data == subject:
                    details += ". Data inferred from route names."
                action = operation({r[0] for r in routes}, subject.lower())
                service = capability(
                    owner,
                    api,
                    "http-" + (key or "*"),
                    f"{subject} service",
                    action,
                    details,
                    data,
                )
                for route in routes:
                    for consumer in sorted(consumers[p.path, resource(route[1])]):
                        link("Serving", service, consumer)
        if evidence.workers:
            worker = owner
            if resources or evidence.ui:
                worker = identifier("worker", owner)
                add(
                    worker,
                    "ApplicationComponent",
                    f"{p.name} workers",
                    "Background processing in the same project.",
                )
                link("Composition", owner, worker)
            interface = boundary(
                worker,
                f"{p.name} job entry point",
                "Background handlers or scheduled jobs.",
            )
            for key, names in groups({n: [n] for n in evidence.workers}, limit):
                subject = (
                    human(re.sub(r"(Worker|Job|Consumer)$", "", key or "Other"))
                    or "Background"
                )
                data = evidence.workers.get(key, "")
                action = f"Process {subject.lower()} jobs"
                if subject.split()[0].lower() in {
                    "send",
                    "deliver",
                    "publish",
                    "sync",
                    "process",
                    "generate",
                    "import",
                    "export",
                    "handle",
                    "update",
                    "refresh",
                    "rebuild",
                    "archive",
                    "consume",
                    "notify",
                    "reconcile",
                }:
                    action = subject
                capability(
                    worker,
                    interface,
                    "job-" + (key or "*"),
                    subject + " processing",
                    action,
                    ", ".join(names[:5])
                    + (f" and {len(names) - 5} more jobs" if len(names) > 5 else ""),
                    data,
                )
        if evidence.ui:
            interface = boundary(owner, f"{p.name} UI", "Detected frontend project.")
            topics = sorted(screens[p.path])
            action = f"Present {p.name} screens"
            if topics and len(topics) <= 3:
                action = "Present " + ", ".join(topics)
            capability(
                owner,
                interface,
                "ui",
                f"{p.name} user interaction",
                action,
                "Inferred from frontend framework.",
            )
