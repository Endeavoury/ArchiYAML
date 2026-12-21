import { select } from "d3-selection";
import { zoom, zoomIdentity } from "d3-zoom";
import "d3-transition";
import {
  createElement,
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
import { render, line, ink } from "./diagram.js";
import { palette, relationshipTypes } from "./notation.js";

const $ = (id) => document.getElementById(id);
const html = (tag, content = "", cls = "") => {
  const element = document.createElement(tag);
  element.textContent = content;
  element.className = cls;
  return element;
};
function button(title, icon, action, cls = "bordered") {
  const b = html("button", "", cls);
  b.append(createElement(icon), html("span", title));
  b.onclick = action;
  b.title = title;
  return b;
}
for (const [id, icon] of Object.entries({
  toggle: PanelLeft,
  shareView: Link2,
  open: FolderOpen,
  export: Download,
  searchBox: Search,
  reload: RefreshCw,
  layout: Network,
  labels: Tags,
  legend: BookOpen,
  minus: Minus,
  plus: Plus,
  fit: Maximize,
})) {
  $(id).prepend(createElement(icon));
}
const staticProject = document.body?.dataset.project;
const picker = document.querySelector(".picker");
picker.prepend(createElement(FileCode));
picker.append(createElement(ChevronDown));
const dialog = document.querySelector("dialog");
const modalBody = $("dialogBody");
function modal(title, message) {
  dialog.querySelector("h3").textContent = title;
  modalBody.replaceChildren();
  if (message) modalBody.append(html("p", message));
  if (!dialog.open) dialog.showModal();
}
document.querySelectorAll(".close").forEach((b) => {
  b.append(createElement(X));
  b.onclick = () => (b.closest("dialog") ? dialog.close() : clearDetails());
});
function fail(error) {
  modal("Could not open diagram", error.message);
}
const svg = select("#map");
let data,
  kinds,
  view,
  diagram,
  warnings,
  project,
  automatic = false,
  labels = true,
  requestId = 0;
let views = [],
  uploads = null;
const all = () => ({
  id: "all",
  name: "All elements",
  nodes: data.elements.map((n) => ({ ref: n.id })),
  edges: data.relationships.map((r) => ({ ref: r.id })),
});
const groupName = (group) =>
  group === "implementation_migration"
    ? "Implementation & migration"
    : group[0].toUpperCase() + group.slice(1);
function swatch(group) {
  const dot = html("i", "", "dot");
  const [fill, border] = palette[group];
  dot.style.backgroundColor = fill;
  dot.style.borderColor = border;
  return dot;
}
function layer(group) {
  const label = html("span", groupName(group), "swatch");
  label.prepend(swatch(group));
  return label;
}
const zoomer = zoom()
  .scaleExtent([0.01, 6])
  .extent(() => [
    [0, 0],
    [$("map").clientWidth, $("map").clientHeight],
  ])
  .on("zoom", (e) => {
    diagram?.stage.attr("transform", e.transform);
    $("percent").textContent = Math.round(e.transform.k * 100) + "%";
  });
svg
  .call(zoomer)
  .on("dblclick.zoom", null)
  .on("click", () => clearDetails());
function fit(scale) {
  if (!diagram) return;
  const [x, y, w, h] = diagram.box,
    available = $("map").clientWidth,
    width =
      available -
      (available > 720 && !$("details").hidden
        ? $("details").offsetWidth + 16
        : 0),
    height = $("map").clientHeight;
  const k =
    scale ??
    Math.max(0.01, Math.min((width - 64) / w, (height - 112) / h, 1.3));
  svg.call(
    zoomer.transform,
    zoomIdentity
      .translate(
        width / 2 - (x + w / 2) * k,
        (height - 46) / 2 - (y + h / 2) * k,
      )
      .scale(k),
  );
}
$("fit").onclick = () => fit();
$("percent").onclick = () => fit(1);
$("minus").onclick = () => svg.call(zoomer.scaleBy, 0.8);
$("plus").onclick = () => svg.call(zoomer.scaleBy, 1.25);
new ResizeObserver(() => fit()).observe($("canvas"));
$("toggle").onclick = () =>
  document.body.classList.toggle(
    matchMedia("(max-width:860px)").matches ? "expanded" : "closed",
  );
function showLegend() {
  modal(
    "Diagram legend",
    "Layer colors follow the ArchiMate 3.2 reference cards. Select a symbol or line on the canvas to inspect its meaning.",
  );
  for (const group of Object.keys(palette)) {
    const row = html("div", "", "legendRow");
    row.append(layer(group));
    modalBody.append(row);
  }
  modalBody.append(html("h3", "Relationships"));
  for (const type of relationshipTypes) {
    const row = html("div", "", "legendRow");
    const s = select(row).append("svg").attr("viewBox", "0 0 88 24");
    line(
      s,
      s.append("defs"),
      { type, accessMode: "readWrite" },
      "M4 12H84",
      ink,
      "legend" + type,
    );
    row.append(html("span", type === "Access" ? "Access (read/write)" : type));
    modalBody.append(row);
  }
}
$("legend").onclick = showLegend;
function shareUrl(item) {
  return linkFor(window.location, staticProject ? null : project, view, item);
}
function address(item) {
  if (!view || window.location.protocol === "about:") return;
  const url = uploads ? window.location.pathname : shareUrl(item);
  window.history.replaceState(null, "", url);
}
async function copyLink(control, item) {
  const url = shareUrl(item);
  try {
    await window.navigator.clipboard.writeText(url);
    const label = control.querySelector("span");
    label.textContent = "Copied!";
    control.classList.add("copied");
    setTimeout(() => {
      label.textContent = control.title;
      control.classList.remove("copied");
    }, 1800);
  } catch {
    modal("Copy link", "Select and copy the address below.");
    const input = html("input");
    input.value = url;
    input.readOnly = true;
    input.setAttribute("aria-label", "Share address");
    modalBody.append(input);
    input.select();
  }
}
$("shareView").onclick = () => copyLink($("shareView"));
function clearDetails() {
  address();
  $("details").hidden = true;
  svg.selectAll(".selected").classed("selected", false);
  document
    .querySelectorAll(".entry.active")
    .forEach((e) => e.classList.remove("active"));
}
function displayName(item) {
  if (item.name || !item.source) return item.name || item.id;
  const endpoint = (id) => data.elements.find((e) => e.id === id)?.name || id;
  return (
    endpoint(item.source) +
    (item.type === "Association" && !item.directed ? " — " : " → ") +
    endpoint(item.target)
  );
}
function inspect(item) {
  clearDetails();
  const info = kinds[item.type],
    content = $("content");
  const visible = svg
    .selectAll(".item")
    .filter(function () {
      return this.dataset.id === item.id;
    })
    .classed("selected", true);
  document
    .querySelectorAll(".entry")
    .forEach((b) => b.classList.toggle("active", b.dataset.id === item.id));
  content.replaceChildren(
    item.group ? layer(item.group) : html("p", "Relationship"),
    html("h3", displayName(item)),
  );
  if (!uploads) {
    const title = item.group ? "Copy element link" : "Copy relationship link";
    const share = button(title, Link2, () => copyLink(share, item));
    share.id = "shareItem";
    content.append(share);
  }
  address(item);
  if (item.description) content.append(html("p", item.description));
  content.append(html("h2", info.label), html("p", info.definition));
  function fields(name, obj) {
    if (!obj || !Object.keys(obj).length) return;
    const list = html("dl");
    for (const [key, value] of Object.entries(obj)) {
      list.append(
        html("dt", key),
        html(
          "dd",
          typeof value === "string" ? value : JSON.stringify(value, null, 2),
        ),
      );
    }
    content.append(html("h2", name), list);
  }
  const { metadata, properties, description, name, ...details } = item;
  fields("Identity", details);
  fields("Metadata", metadata);
  fields("Properties", properties);
  const related = views.filter(
    (v) =>
      v !== view && [...v.nodes, ...v.edges].some((r) => r.ref === item.id),
  );
  if (related.length || visible.empty()) {
    content.append(html("h2", "Other views"));
    if (!related.length) content.append(html("p", "No named views"));
    for (const v of related) {
      const group = architecture(v);
      content.append(
        button(group ? group + " · " + v.name : v.name, ArrowRight, () => {
          $("search").value = "";
          choose(v);
          inspect(item);
        }),
      );
    }
  }
  $("details").hidden = false;
  $("details").scrollTop = 0;
  document.body.classList.remove("expanded");
}
function draw() {
  if (!view) return;
  try {
    clearDetails();
    diagram = render(svg, data, view, { automatic, labels, onSelect: inspect });
    $("empty").hidden = !!view.nodes.length;
    $("empty").textContent = "This view has no elements.";
    $("export").disabled = !view.nodes.length;
    $("layout").setAttribute("aria-pressed", automatic);
    $("labels").setAttribute("aria-pressed", labels);
    const ids = new Set(view.nodes.map((n) => n.ref));
    const groups = new Set(
      data.elements.filter((n) => ids.has(n.id)).map((n) => n.group),
    );
    $("layers").replaceChildren(...Array.from(groups, layer));
    fit();
  } catch (err) {
    diagram = null;
    $("export").disabled = true;
    fail(err);
  }
}
$("layout").onclick = () => {
  automatic = !automatic;
  draw();
};
$("labels").onclick = () => {
  labels = !labels;
  draw();
};
function architecture(v) {
  const name = v.metadata?.labels?.architecture;
  return name ? name[0].toUpperCase() + name.slice(1) : "";
}
function populate() {
  if (!data) return;
  const query = $("search").value.toLowerCase().trim();
  const matches = (item) =>
    [
      item.name,
      item.id,
      item.type,
      item.group,
      item.properties?.parentOrganization,
    ].some((v) => typeof v === "string" && v.toLowerCase().includes(query));
  const found = views.filter(
    (v) => matches(v) || architecture(v).toLowerCase().includes(query),
  );
  const nav = $("views");
  nav.replaceChildren();
  const levels = new Map();
  for (const v of found) {
    const group = architecture(v);
    if (!levels.has(group)) levels.set(group, []);
    levels.get(group).push(v);
  }
  for (const [group, items] of levels) {
    let container = nav;
    if (group) {
      container = html("details");
      container.open = !!query || items.includes(view);
      const summary = html("summary");
      summary.append(
        createElement(ChevronRight),
        html("span", group),
        html("small", items.length),
      );
      container.append(summary);
      nav.append(container);
    }
    for (const v of items) {
      const entry = button(
        v.name,
        Workflow,
        () => choose(v),
        v === view ? "active" : "",
      );
      entry.title = v.description || v.name;
      container.append(entry);
    }
  }
  $("viewCount").textContent = found.length;
  for (const [items, target, count] of [
    [data.elements, "tree", "elementCount"],
    [data.relationships, "relations", "relCount"],
  ]) {
    const rows = items.filter(matches);
    const groups = new Map();
    for (const row of rows) {
      const key = row.group || row.type;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(row);
    }
    $(count).textContent = rows.length;
    $(target).replaceChildren();
    for (const [key, rows] of groups) {
      const details = html("details"),
        summary = html("summary");
      details.open = !!query;
      summary.append(createElement(ChevronRight));
      if (target === "tree") summary.append(swatch(key));
      summary.append(html("span", groupName(key)), html("small", rows.length));
      details.append(summary);
      for (const row of rows) {
        const entry = button(
          displayName(row),
          row.source ? ArrowRight : Box,
          () => inspect(row),
          "entry",
        );
        entry.dataset.id = row.id;
        details.append(entry);
      }
      $(target).append(details);
    }
  }
}
$("search").oninput = populate;
function choose(v) {
  view = v;
  $("shareView").hidden = !!uploads;
  automatic = false;
  $("title").textContent = view.name;
  $("counts").textContent =
    view.nodes.length +
    " elements   ·   " +
    view.edges.length +
    " relationships" +
    (view.viewpoint && !view.name.includes(view.viewpoint)
      ? "   ·   " + view.viewpoint
      : "");
  $("title").title = view.description || view.name;
  document.title = view.name + " · ArchiYAML";
  document.body.classList.remove("expanded");
  populate();
  draw();
}
$("status").onclick = () =>
  data &&
  modal(
    "Model validation",
    warnings.length
      ? warnings.join("\n\n")
      : "All structural checks passed. Every relationship in this model has an allow rule in the local ArchiMate 3.2 table.",
  );
$("export").onclick = () => {
  const [x, y, w, h] = diagram.box;
  const clone = $("map").cloneNode(true);
  clone.removeAttribute("id");
  clone.setAttribute("viewBox", [x - 28, y - 28, w + 56, h + 56].join(" "));
  clone.setAttribute("width", w + 56);
  clone.setAttribute("height", h + 56);
  clone.removeAttribute("style");
  clone.querySelector(".stage").removeAttribute("transform");
  clone.querySelectorAll(".item").forEach((e) => {
    e.removeAttribute("tabindex");
    e.removeAttribute("role");
  });
  const text = new XMLSerializer().serializeToString(clone);
  const a = html("a");
  a.download = data.model.id + "-" + view.id + ".svg";
  a.href = URL.createObjectURL(new Blob([text], { type: "image/svg+xml" }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
async function request(path, options) {
  const response = await fetch(path, options);
  if (response.status === 413)
    throw Error("Choose a project folder smaller than 8 MB.");
  const json = await response.json();
  if (!response.ok) throw Error(json.error || "Unable to load model.");
  return json;
}
function followLink() {
  try {
    const target = resolveLink(window.location.hash, data, views);
    $("search").value = "";
    choose(target.view);
    if (target.item) {
      inspect(target.item);
      fit();
    }
  } catch (error) {
    choose(views[0]);
    fail(error);
  }
}
window.addEventListener("hashchange", () => {
  if (data && !uploads) followLink();
});
async function openProject(name, files = null) {
  const sequence = ++requestId;
  try {
    const result = staticProject
      ? { warnings: [], ...(await request("./model.json")) }
      : files
        ? await request("/api/open", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, files }),
          })
        : await request("/api/projects/" + encodeURIComponent(name));
    if (sequence !== requestId) return;
    const restore = !files && (!project || name === project);
    project = name;
    uploads = Boolean(files);
    ({ data, kinds, warnings } = result);
    const select = $("projects");
    select.querySelectorAll("[data-upload]").forEach((opt) => opt.remove());
    if (files) {
      const opt = new Option(name + " (local)", "local:" + name);
      opt.dataset.upload = "true";
      select.add(opt);
    }
    select.value = files ? "local:" + name : name;
    $("projectName").textContent = data.model.name;
    $("reload").disabled = !!files;
    $("status").classList.toggle("warn", warnings.length > 0);
    $("status").replaceChildren(
      createElement(warnings.length ? TriangleAlert : CircleCheck),
      warnings.length ? warnings.length + " unchecked" : "Validated",
    );
    $("search").value = "";
    views = data.views.length ? data.views : [all()];
    if (restore) followLink();
    else choose(views[0]);
  } catch (err) {
    if (sequence !== requestId) return;
    $("projects").value = uploads ? "local:" + project : project;
    fail(err);
  }
}
$("projects").onchange = (e) => openProject(e.target.value);
$("reload").onclick = () => project && openProject(project);
$("open").onclick = () => {
  modal(
    "Open YAML",
    "Choose a project folder containing your model and its element folders, or a single self-contained model. YAML files are sent to this viewer for validation and removed after loading.",
  );
  modalBody.append(
    button("Choose project folder", Folder, () => $("folder").click()),
    button("Choose single YAML file", FileUp, () => $("file").click()),
  );
};
for (const input of [$("file"), $("folder")]) {
  input.onchange = async () => {
    try {
      const files = new Map();
      let bytes = 0;
      for (const f of input.files) {
        const path = f.webkitRelativePath
          ? f.webkitRelativePath.split("/").slice(1).join("/")
          : f.name;
        if (!/^[^/]+(\/[^/]+)?\.ya?ml$/.test(path)) continue;
        bytes += f.size;
        if (bytes > 8 * 1024 * 1024 || files.size >= 1000)
          throw Error("Choose up to 1,000 YAML files totaling less than 8 MB.");
        files.set(path, await f.text());
      }
      const projects = Array.from(files.keys()).filter(
        (name) => !name.includes("/"),
      );
      if (!projects.length) throw Error("No top-level YAML project found.");
      const start = (name) => {
        dialog.close();
        openProject(name, Object.fromEntries(files));
      };
      if (projects.length === 1) start(projects[0]);
      else {
        modal("Select a project file");
        for (const name of projects)
          modalBody.append(button(name, FileCode, () => start(name)));
      }
    } catch (e) {
      fail(e);
    } finally {
      input.value = "";
    }
  };
}
document.addEventListener("keydown", (ev) => {
  if (dialog.open) return;
  if (ev.key === "Escape") {
    clearDetails();
    document.body.classList.remove("expanded");
  }
  if (ev.key === "/" && document.activeElement !== $("search")) {
    ev.preventDefault();
    document.body.classList.remove("closed");
    document.body.classList.add("expanded");
    $("search").focus();
  }
});
async function init() {
  try {
    if (staticProject) {
      $("open").hidden = true;
      $("reload").hidden = true;
      $("projects").disabled = true;
      if (document.body.dataset.source) {
        const source = html("a", "View YAML", "bordered");
        source.href = document.body.dataset.source;
        $("open").before(source);
      }
    }
    const names = staticProject
      ? [staticProject]
      : await request("/api/projects");
    for (const name of names) $("projects").add(new Option(name, name));
    const requested =
      !staticProject &&
      new URL(window.location.href).searchParams.get("project");
    if (requested && !names.includes(requested))
      throw Error("This project is no longer available.");
    if (names.length) await openProject(requested || names[0]);
    else {
      $("empty").hidden = false;
      $("empty").textContent =
        "Open a YAML project or mount a folder at /models.";
    }
  } catch (e) {
    fail(e);
  }
}
init();
