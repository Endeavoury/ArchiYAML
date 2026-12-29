import { differences } from "./compare.js";
import {
  Component,
  Directive,
  ElementRef,
  HostListener,
  computed,
  effect,
  inject,
  input,
  signal,
  viewChild,
} from "@angular/core";
import { bootstrapApplication } from "@angular/platform-browser";
import { BrnButton } from "@spartan-ng/brain/button";
import { BrnCollapsibleImports } from "@spartan-ng/brain/collapsible";
import { BrnInput } from "@spartan-ng/brain/input";
import { BrnToggle } from "@spartan-ng/brain/toggle";
import { select } from "d3-selection";
import {
  createElement,
  MessageCircle,
  FolderOpen,
  Link2,
  PanelLeft,
  ChevronDown,
  ChevronRight,
  Download,
  Search,
  RefreshCw,
  Network,
  Tags,
  BookOpen,
  Plus,
  Minus,
  Maximize,
  X,
  CircleCheck,
  TriangleAlert,
  Workflow,
  FileCode,
  Folder,
  Box,
  ArrowRight,
  FileUp,
} from "lucide";
import { linkFor, resolveLink } from "./links.js";
import { line, ink } from "./diagram.js";
import { palette, relationshipTypes } from "./notation.js";
import { canvas } from "./canvas";
import {
  groupBy,
  request,
  readFiles,
  type View,
  type Concept,
  type Snapshot,
  type Fields,
} from "./model";

const icons = {
  MessageCircle,
  FolderOpen,
  Link2,
  PanelLeft,
  ChevronDown,
  ChevronRight,
  Download,
  Search,
  RefreshCw,
  Network,
  Tags,
  BookOpen,
  Plus,
  Minus,
  Maximize,
  X,
  CircleCheck,
  TriangleAlert,
  Workflow,
  FileCode,
  Folder,
  Box,
  ArrowRight,
  FileUp,
};
@Directive({ selector: "i[icon]", host: { "aria-hidden": "true" } })
class Icon {
  readonly icon = input.required<keyof typeof icons>();
  private host = inject(ElementRef<HTMLElement>);
  constructor() {
    effect(() =>
      this.host.nativeElement.replaceChildren(
        createElement(icons[this.icon()]),
      ),
    );
  }
}
@Directive({ selector: "svg[arrow]" })
class Arrow {
  readonly arrow = input.required<string>();
  private host = inject(ElementRef<SVGSVGElement>);
  ngOnInit() {
    const svg = select(this.host.nativeElement);
    line(
      svg,
      svg.append("defs"),
      { type: this.arrow(), accessMode: "readWrite" },
      "M4 12H84",
      ink,
      "legend" + this.arrow(),
    );
  }
}

const titleCase = (s: string) => (s ? s[0].toUpperCase() + s.slice(1) : "");
const level = (v: View) => titleCase(v.metadata?.labels?.architecture ?? "");
const groupName = (s: string) =>
  s === "implementation_migration"
    ? "Implementation & migration"
    : titleCase(s);
const fields = (values?: Fields) =>
  Object.entries(values ?? {}).map(([key, v]) => ({
    key,
    value: typeof v === "string" ? v : JSON.stringify(v, null, 2),
  }));
type Modal = {
  title: string;
  message?: string;
  kind?: "legend" | "upload" | "quality" | "chat" | "compare";
  url?: string;
  picker?: Awaited<ReturnType<typeof readFiles>>;
};

@Component({
  selector: "archy-viewer",
  imports: [
    BrnButton,
    BrnInput,
    BrnToggle,
    ...BrnCollapsibleImports,
    Icon,
    Arrow,
  ],
  templateUrl: "./viewer.html",
})
class Viewer {
  readonly tools = signal(false);
  readonly dark = signal(false);
  readonly miniature = signal(false);
  readonly dragging = signal(false);
  readonly compareRows = signal<ReturnType<typeof differences>>([]);
  readonly context = signal<{ x: number; y: number } | null>(null);
  readonly mini = signal<
    { id: string; x: number; y: number; width: number; height: number }[]
  >([]);
  readonly miniBox = signal("0 0 1 1");
  readonly windowBox = signal([0, 0, 1, 1]);
  private gesture?: {
    node: SVGGElement;
    id: string;
    x: number;
    y: number;
    k: number;
    transform: string;
    pointer: number;
  };

  toggleTheme() {
    this.dark.set(!this.dark());
    document.body.classList.toggle("night", this.dark());
  }
  async present() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.getElementById("canvas")!.requestFullscreen();
    } catch (error) {
      this.fail(error);
    }
  }
  async compareFile(input: HTMLInputElement) {
    const file = input.files?.[0];
    input.value = "";
    if (!file || !this.data()) return;
    try {
      if (file.size > 8 * 1024 * 1024)
        throw Error("Choose an export smaller than 8 MB.");
      const json = JSON.parse(await file.text());
      const rows = differences(json.data ?? json, this.data());
      this.compareRows.set(rows);
      this.graph.mark(rows);
      this.show({
        title: "Architecture comparison",
        kind: "compare",
        message:
          rows.length +
          " changes from " +
          file.name +
          " to this model. Added and changed records are outlined in the current view.",
      });
    } catch (error) {
      this.fail(error);
    }
  }
  @HostListener("document:click", ["$event"])
  dismiss(event: MouseEvent) {
    this.context.set(null);
    if (!(event.target as Element).closest(".workspace-tools"))
      this.tools.set(false);
  }
  menu(event: MouseEvent) {
    const id = (event.target as Element).closest<SVGGElement>(".item")?.dataset
      .id;
    const model = this.data();
    if (!id || !model) return;
    const record = [...model.elements, ...model.relationships].find(
      (x) => x.id === id,
    );
    if (!record) return;
    event.preventDefault();
    this.inspect(record);
    this.context.set({
      x: Math.max(0, Math.min(event.clientX, window.innerWidth - 210)),
      y: Math.max(0, Math.min(event.clientY, window.innerHeight - 156)),
    });
  }
  startMove(event: PointerEvent) {
    if (!this.dragging() || event.button !== 0 || this.editing) return;
    const node = (event.target as Element).closest<SVGGElement>(".item");
    const id = node?.dataset.id;
    if (!node || !id || !Object.hasOwn(this.graph.positions(), id)) return;
    node.setPointerCapture(event.pointerId);
    this.gesture = {
      node,
      id,
      x: event.clientX,
      y: event.clientY,
      k: node.getScreenCTM()?.a || 1,
      transform: node.getAttribute("transform") || "",
      pointer: event.pointerId,
    };
  }
  drag(event: PointerEvent, finish = false) {
    const g = this.gesture;
    if (!g || event.pointerId !== g.pointer) return;
    const dx = Math.round((event.clientX - g.x) / g.k),
      dy = Math.round((event.clientY - g.y) / g.k);
    if (!finish) {
      g.node.setAttribute(
        "transform",
        "translate(" + dx + "," + dy + ") " + g.transform,
      );
      return;
    }
    g.node.setAttribute("transform", g.transform);
    this.gesture = undefined;
    if (event.type === "pointercancel" || (!dx && !dy)) return;
    if (this.snapshot()?.revision) void this.move(g.id, dx, dy);
    else {
      const view = this.current()!;
      const positions = this.graph.positions();
      positions[g.id].x += dx;
      positions[g.id].y += dy;
      view.nodes = view.nodes.map((n) => ({ ...n, bounds: positions[n.ref] }));
      this.automatic.set(false);
      this.draw();
    }
  }
  private events?: EventSource;
  async activity() {
    try {
      const rows = await request<[number, string, string][]>(
        "/api/workspace/activity",
        { headers: { Authorization: "Bearer " + this.editToken() } },
      );
      this.show({
        title: "Workspace history",
        message: rows.map((r) => r.join(" · ")).join("\n"),
      });
    } catch (error) {
      this.fail(error);
    }
  }
  async saveRecord(id: string, name: string, description: string) {
    const revision = this.snapshot()?.revision;
    if (!revision || this.editing || !this.editToken()) return;
    this.editing = true;
    const seq = this.requestId;
    try {
      await request("/api/workspace/record", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: "Bearer " + this.editToken(),
        },
        body: JSON.stringify({
          revision,
          id,
          fields: {
            ...(name.trim() ? { name } : {}),
            ...(description.trim() ? { description } : {}),
          },
        }),
      });
      if (seq === this.requestId) await this.open(this.project());
    } catch (error) {
      this.fail(error);
    } finally {
      this.editing = false;
    }
  }

  private refresh?: number;
  private editing = false;
  readonly editToken = signal("");
  readonly question = signal("");
  readonly response = signal("");
  readonly citations = signal<string[]>([]);
  readonly asking = signal(false);
  startChat() {
    this.question.set("");
    this.response.set("");
    this.citations.set([]);
    this.show({ kind: "chat", title: "Ask about " + this.current()!.name });
  }
  async ask() {
    if (this.asking()) return;
    this.asking.set(true);
    const view = this.current();
    const sequence = this.requestId;
    this.response.set("");
    this.citations.set([]);
    try {
      const answer = await request<{
        answer: string;
        ids: string[];
        warnings: string[];
      }>("/api/projects/" + encodeURIComponent(this.project()) + "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ view: view!.id, question: this.question() }),
      });
      if (sequence !== this.requestId || this.current() !== view) return;
      this.response.set([answer.answer, ...answer.warnings].join("\n"));
      this.citations.set(answer.ids);
    } catch (error) {
      this.response.set(String(error));
    } finally {
      this.asking.set(false);
    }
  }
  async move(id: string, dx: number, dy: number) {
    const revision = this.snapshot()?.revision;
    if (!revision || !this.editToken() || this.editing) return;
    const bounds = this.graph.positions();
    if (!bounds[id]) return;
    bounds[id].x += dx;
    bounds[id].y += dy;
    const sequence = this.requestId;
    this.editing = true;
    try {
      await request("/api/workspace/layout", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: "Bearer " + this.editToken(),
        },
        body: JSON.stringify({ revision, view: this.current()!.id, bounds }),
      });
      if (sequence === this.requestId) await this.open(this.project());
    } catch (error) {
      this.fail(error);
    } finally {
      this.editing = false;
    }
  }
  async sync() {
    if (
      this.editing ||
      this.gesture ||
      document.querySelector("#details details.workspace[open]") ||
      document.hidden ||
      this.dialog().nativeElement.open
    )
      return;
    const revision = this.snapshot()?.revision;
    if (!revision) return;
    try {
      const latest = await request<{ revision: number }>(
        "/api/workspace/revision",
      );
      if (
        this.snapshot()?.revision === revision &&
        latest.revision > revision &&
        !this.editing
      )
        await this.open(this.project());
    } catch (error) {
      this.fail(error);
    }
  }
  readonly metrics = signal<{ label: string; ids: string[] }[]>([]);
  async quality() {
    try {
      const q = await request<{
        counts: { elements: number; relationships: number; views: number };
        missingOwner: string[];
        missingDescription: string[];
        orphans: string[];
        unchecked: string[];
        violations: {
          rule: string;
          field: string;
          id: string;
          severity: string;
        }[];
      }>("/api/projects/" + encodeURIComponent(this.project()) + "/quality");
      const n = q.counts.elements;
      const coverage = (ids: string[]) =>
        n ? Math.round(((n - ids.length) * 100) / n) + "%" : "N/A";
      this.metrics.set([
        {
          label: "Ownership " + coverage(q.missingOwner) + " · missing",
          ids: q.missingOwner,
        },
        {
          label:
            "Descriptions " + coverage(q.missingDescription) + " · missing",
          ids: q.missingDescription,
        },
        { label: "Isolated elements", ids: q.orphans },
        { label: "Unchecked links", ids: q.unchecked },
        ...groupBy(
          q.violations,
          (v) => v.severity + " · " + v.rule + " · " + v.field,
        ).map((g) => ({ label: g.name, ids: g.rows.map((v) => v.id) })),
      ]);
      this.show({
        kind: "quality",
        title: "Architecture quality",
        message:
          n +
          " elements · " +
          q.counts.relationships +
          " relationships · " +
          q.counts.views +
          " views · " +
          q.violations.length +
          " policy findings",
      });
    } catch (error) {
      this.fail(error);
    }
  }
  locate(id: string) {
    const data = this.data()!;
    const record = [...data.elements, ...data.relationships].find(
      (e) => e.id === id,
    );
    const view = this.views().find((v) =>
      [...v.nodes, ...v.edges].some((r) => r.ref === id),
    );
    this.dialog().nativeElement.close();
    if (record) this.choose(view ?? this.current()!, record);
  }
  readonly exportFormats = [
    { format: "SVG", description: "Vector graphic" },
    { format: "PNG", description: "Image" },
    { format: "PDF", description: "Document" },
  ];
  readonly exportOpen = signal(false);
  private exportGroup =
    viewChild.required<ElementRef<HTMLElement>>("exportGroup");
  private exportButton =
    viewChild.required<ElementRef<HTMLButtonElement>>("exportButton");

  @HostListener("document:click", ["$event"])
  @HostListener("document:focusin", ["$event"])
  dismissExport(event: Event) {
    if (
      this.exportOpen() &&
      !event.composedPath().includes(this.exportGroup().nativeElement)
    )
      this.exportOpen.set(false);
  }
  closeExport() {
    this.exportOpen.set(false);
    this.exportButton().nativeElement.focus();
  }
  exportDiagram(format: string) {
    this.closeExport();
    this.graph
      .download(
        this.data()!.model.id +
          "-" +
          this.current()!.id +
          "." +
          format.toLowerCase(),
      )
      .catch((e) => this.fail(e));
  }
  readonly staticProject = document.body.dataset.project;
  readonly source = document.body.dataset.source;
  readonly examples: { name: string; file: string; href: string }[] =
    JSON.parse(document.body.dataset.examples ?? "[]");
  readonly demoRoot = this.examples.length
    ? new URL("./", location.href).href.replace(/view\/[\w-]+\/$/, "")
    : "";
  switchExample(picker: HTMLSelectElement) {
    const destination = this.examples.find((e) => e.file === picker.value);
    picker.value = this.staticProject!;
    if (destination && destination.file !== this.staticProject)
      location.assign(new URL(destination.href, this.demoRoot).href);
  }
  readonly projects = signal<string[]>([]);
  readonly project = signal("");
  readonly uploaded = signal(false);
  readonly snapshot = signal<Snapshot | null>(null);
  readonly views = signal<View[]>([]);
  readonly current = signal<View | null>(null);
  readonly selected = signal<Concept | null>(null);
  readonly query = signal("");
  readonly automatic = signal(false);
  readonly labels = signal(true);
  readonly percent = signal(100);
  readonly copied = signal("");
  readonly error = signal(false);
  readonly modal = signal<Modal>({ title: "" });
  readonly groupName = groupName;
  readonly level = level;
  readonly colors: Record<string, string[]> = palette;
  readonly groups = Object.keys(palette);
  readonly relationshipTypes = relationshipTypes;
  readonly data = computed(() => this.snapshot()?.data);
  readonly disclaimer = computed(() => {
    const value = this.data()?.model.properties?.["disclaimer"];
    return typeof value === "string" ? value : "";
  });
  readonly warnings = computed(() => this.snapshot()?.warnings ?? []);
  readonly selectedInfo = computed(() => {
    const item = this.selected();
    if (!item) return null;
    const { metadata, properties, description, name, ...details } = item;
    const { links = [], ...attributes } = metadata ?? {};
    return {
      item,
      links,
      decisions: (
        (this.data()?.model.properties?.["archiyaml.decisions"] ?? []) as {
          refs: string[];
          id: string;
          title: string;
          status: string;
          url: string;
        }[]
      ).filter((d) => d.refs.includes(item.id)),
      connections: this.connections(item),
      kind: this.snapshot()?.kinds[item.type],
      fields: [
        { name: "Identity", values: fields(details) },
        { name: "Metadata", values: fields(attributes) },
        { name: "Properties", values: fields(properties) },
      ],
      visible: [...this.current()!.nodes, ...this.current()!.edges].some(
        (r) => r.ref === item.id,
      ),
      related: this.views().filter(
        (v) =>
          v !== this.current() &&
          [...v.nodes, ...v.edges].some((r) => r.ref === item.id),
      ),
    };
  });
  readonly layers = computed(() => {
    const ids = new Set(this.current()?.nodes.map((n) => n.ref));
    return [
      ...new Set(
        this.data()
          ?.elements.filter((n) => ids.has(n.id))
          .map((n) => n.group!),
      ),
    ];
  });
  readonly panel = computed(() => {
    const search = this.query().trim().toLowerCase();
    const matches = (item: Concept | View) =>
      [
        item.name,
        item.id,
        item.properties?.["parentOrganization"],
        ...("nodes" in item
          ? [level(item), item.viewpoint]
          : [item.type, item.group]),
      ].some(
        (text) =>
          typeof text === "string" && text.toLowerCase().includes(search),
      );
    const views = this.views().filter(matches);
    const sections = [
      {
        name: "Elements",
        id: "tree",
        count: "elementCount",
        rows: this.data()?.elements ?? [],
      },
      {
        name: "Relationships",
        id: "relations",
        count: "relCount",
        rows: this.data()?.relationships ?? [],
      },
    ].map((section) => {
      const items = section.rows.filter(matches);
      return {
        ...section,
        total: items.length,
        groups: groupBy(items, (item) => item.group || item.type),
      };
    });
    return { views: groupBy(views, level), total: views.length, sections };
  });
  private map = viewChild.required<ElementRef<SVGSVGElement>>("map");
  private dialog = viewChild.required<ElementRef<HTMLDialogElement>>("dialog");
  private search = viewChild.required<ElementRef<HTMLInputElement>>("search");
  private inspector = viewChild.required<ElementRef<HTMLElement>>("inspector");
  private requestId = 0;
  graph!: ReturnType<typeof canvas>;

  async ngAfterViewInit() {
    this.graph = canvas(
      this.map().nativeElement,
      (item) => this.inspect(item),
      (k) => this.percent.set(k),
      (rect) => this.windowBox.set(rect),
      () => !!this.gesture,
    );
    try {
      const names = this.staticProject
        ? [this.staticProject]
        : await request<string[]>("/api/projects");
      this.projects.set(names);
      const requested =
        !this.staticProject &&
        new URL(location.href).searchParams.get("project");
      if (requested && !names.includes(requested))
        throw Error("This project is no longer available.");
      if (names.length) await this.open(requested || names[0]);
    } catch (error) {
      this.fail(error);
    }
  }
  ngOnDestroy() {
    window.clearInterval(this.refresh);

    this.events?.close();
    this.graph?.destroy();
  }
  async open(name: string, files?: Record<string, string>) {
    this.exportOpen.set(false);
    const sequence = ++this.requestId;
    try {
      const result = this.staticProject
        ? await request<Snapshot>(
            this.demoRoot ? this.demoRoot + "model.json" : "./model.json",
          )
        : files
          ? await request<Snapshot>("/api/open", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ name, files }),
            })
          : await request<Snapshot>(
              "/api/projects/" + encodeURIComponent(name),
            );
      if (sequence !== this.requestId) return;
      const restore = !files && (!this.project() || name === this.project());
      window.clearInterval(this.refresh);

      this.events?.close();
      this.dragging.set(false);
      this.compareRows.set([]);
      if (result.revision) {
        if (typeof EventSource !== "undefined") {
          this.events = new EventSource("/api/workspace/events");
          this.events.onmessage = (e) => {
            if (Number(e.data) > (result.revision ?? 0)) void this.sync();
          };
        }
        this.refresh = window.setInterval(() => this.sync(), 2000);
      } else this.editToken.set("");
      this.snapshot.set(result);
      this.project.set(name);
      this.uploaded.set(!!files);
      const { views, elements, relationships } = result.data;
      this.views.set(
        views.length
          ? views
          : [
              {
                id: "all",
                name: "All elements",
                nodes: elements.map((n) => ({ ref: n.id })),
                edges: relationships.map((r) => ({ ref: r.id })),
              },
            ],
      );
      this.query.set("");
      if (restore) this.followLink();
      else this.choose(this.views()[0]);
    } catch (error) {
      if (sequence === this.requestId) this.fail(error);
    }
  }
  @HostListener("window:hashchange")
  followLink() {
    if (!this.data() || this.uploaded()) return;
    try {
      const viewId = this.demoRoot
        ? location.pathname.match(/\/view\/([\w-]+)\//)?.[1]
        : "";
      const target = resolveLink(
        location.hash,
        this.data(),
        this.views(),
        viewId,
      );
      this.query.set("");
      this.choose(target.view, target.item);
    } catch (error) {
      this.choose(this.views()[0]);
      this.fail(error);
    }
  }
  choose(v: View, item?: Concept) {
    this.current.set(v);
    this.automatic.set(false);
    document.title = v.name + " · ArchiYAML";
    document.body.classList.remove("expanded");
    this.draw();
    if (item) this.inspect(item);
  }
  draw() {
    const view = this.current();
    if (!view) return;
    try {
      this.error.set(false);
      this.inspect(null);
      this.graph.draw(this.data()!, view, this.automatic(), this.labels());
      this.graph.mark(this.compareRows());
      this.miniBox.set(this.graph.box().join(" "));
      this.mini.set(
        Object.entries(this.graph.positions()).map(([id, b]) => ({
          id,
          ...(b as { x: number; y: number; width: number; height: number }),
        })),
      );
    } catch (error) {
      this.error.set(true);
      this.fail(error);
    }
  }
  private connections(item: Concept) {
    const data = this.data()!;
    const current = this.current()!;
    const concepts = new Map(
      [...data.elements, ...data.relationships].map((c) => [c.id, c]),
    );
    const viewFor = (edge: Concept) => {
      const shows = (v: View) => v.edges.some((r) => r.ref === edge.id);
      return shows(current) ? current : this.views().find(shows);
    };
    const endpoints = (["source", "target"] as const).flatMap((side) => {
      const id = item[side];
      if (!id) return [];
      const neighbor = concepts.get(id);
      const view = viewFor(item);
      if (!neighbor || !view) return [];
      const direction =
        item.type === "Association" && !item.directed
          ? "Endpoint"
          : titleCase(side);
      return [{ edge: item, neighbor, view, direction }];
    });
    const adjacent = data.relationships.flatMap((edge) => {
      const outgoing = edge.source === item.id;
      if (!outgoing && edge.target !== item.id) return [];
      const neighbor = concepts.get((outgoing ? edge.target : edge.source)!);
      const view = viewFor(edge);
      if (!neighbor || !view) return [];
      const direction =
        edge.type === "Association" && !edge.directed
          ? "—"
          : outgoing
            ? "→"
            : "←";
      return [{ edge, neighbor, view, direction }];
    });
    return [...endpoints, ...adjacent];
  }
  displayName(item: Concept) {
    if (item.name || !item.source) return item.name || item.id;
    const endpoint = (id: string) =>
      this.data()?.elements.find((e) => e.id === id)?.name || id;
    return (
      endpoint(item.source) +
      (item.type === "Association" && !item.directed ? " — " : " → ") +
      endpoint(item.target!)
    );
  }
  async trace(item: Concept, direction: string, depth: string, kind: string) {
    const params = new URLSearchParams({ depth, direction, kind });
    try {
      const result = await request<{
        data: {
          items: {
            name: string;
            id: string;
            path: {
              id: string;
              type: string;
              source: string;
              target: string;
              views: string[];
            }[];
          }[];
          truncated: boolean;
        };
        warnings: string[];
      }>(
        "/api/projects/" +
          encodeURIComponent(this.project()) +
          "/impact/" +
          encodeURIComponent(item.id) +
          "?" +
          params,
      );
      const lines = result.data.items.map(
        (n) =>
          n.name +
          " (" +
          n.id +
          ")\n" +
          n.path
            .map(
              (e) =>
                e.source +
                " — " +
                e.type +
                " [" +
                e.id +
                "] → " +
                e.target +
                " · " +
                e.views.join(", "),
            )
            .join("\n"),
      );
      if (!lines.length) lines.push("No matching paths.");
      if (result.data.truncated) lines.push("Traversal limit reached.");
      this.show({
        title: "Modeled paths from " + item.id,
        message: [...lines, ...result.warnings].join("\n\n"),
      });
    } catch (error) {
      this.fail(error);
    }
  }
  inspect(item: Concept | null) {
    this.selected.set(item);
    this.graph.highlight(item, this.data()?.relationships ?? []);
    this.inspector().nativeElement.scrollTop = 0;
    document.body.classList.remove("expanded");
    if (this.current())
      history.replaceState(
        null,
        "",
        this.uploaded() ? location.pathname : this.shareUrl(item),
      );
  }
  navigate(event: MouseEvent, view: View, item: Concept) {
    if (
      event.ctrlKey ||
      event.metaKey ||
      event.shiftKey ||
      event.altKey ||
      event.button !== 0
    )
      return;
    event.preventDefault();
    this.query.set("");
    this.choose(view, item);
  }
  shareUrl(item: Concept | null, view = this.current()) {
    return linkFor(
      location,
      this.staticProject ? null : this.project(),
      view,
      item,
      this.demoRoot,
    );
  }
  async copy(item: Concept | null) {
    const url = this.shareUrl(item);
    try {
      await navigator.clipboard.writeText(url);
      const id = item?.id || "view";
      this.copied.set(id);
      setTimeout(() => {
        if (this.copied() === id) this.copied.set("");
      }, 1800);
    } catch {
      this.show({
        title: "Copy link",
        message: "Select and copy the address below.",
        url,
      });
    }
  }
  show(modal: Modal) {
    this.modal.set(modal);
    this.dialog().nativeElement.showModal();
  }
  fail(error: unknown) {
    this.show({
      title: "Could not open diagram",
      message: error instanceof Error ? error.message : String(error),
    });
  }
  async upload(input: HTMLInputElement) {
    if (!input.files?.length) return;
    try {
      const picker = await readFiles(input.files);
      if (picker.projects.length === 1)
        this.start(picker.projects[0], picker.files);
      else this.show({ title: "Select a project file", picker });
    } catch (error) {
      this.fail(error);
    } finally {
      input.value = "";
    }
  }
  start(name: string, files: Record<string, string>) {
    this.dialog().nativeElement.close();
    this.open(name, files);
  }
  toggleNav() {
    document.body.classList.toggle(
      matchMedia("(max-width:860px)").matches ? "expanded" : "closed",
    );
  }
  @HostListener("document:keydown", ["$event"])
  key(event: KeyboardEvent) {
    if (this.dialog().nativeElement.open) return;
    if (event.key === "Escape") {
      this.tools.set(false);
      this.context.set(null);
    }
    if (event.key === "Escape" && this.exportOpen()) {
      this.closeExport();
      return;
    }
    if (event.key === "Escape") this.inspect(null);
    const input = this.search().nativeElement;
    if (
      event.key === "/" &&
      !document.activeElement?.matches("input,textarea,select")
    ) {
      event.preventDefault();
      document.body.classList.remove("closed");
      document.body.classList.add("expanded");
      input.focus();
    }
  }
}
bootstrapApplication(Viewer).catch(console.error);
