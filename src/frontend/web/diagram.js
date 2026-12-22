import { Graph, layout } from "@dagrejs/dagre";
import { palette, glyph, marks, lineStyle } from "./notation.js";

export const ink = "#445267";
const color = (value, fallback) =>
  typeof value === "string" && /^#(?:[\da-f]{3}|[\da-f]{6})$/i.test(value)
    ? value
    : fallback;
const fmt = (type) => type.replace(/([a-z])([A-Z])/g, "$1 $2");
const short = (s, n) =>
  s.length > n ? s.slice(0, Math.max(1, n - 1)) + "…" : s;

function place(data, view, automatic) {
  const nodes = new Map(data.elements.map((n) => [n.id, n]));
  const links = new Map(data.relationships.map((r) => [r.id, r]));
  const g = new Graph({ multigraph: true }).setGraph({
    rankdir: view.direction || "TB",
    ranksep: ["LR", "RL"].includes(view.direction) ? 148 : 110,
    nodesep: 64,
    edgesep: 48,
  });
  const pinned = [];
  for (const item of view.nodes) {
    const el = nodes.get(item.ref);
    const size = el.group === "connector" ? [24, 24] : [218, 88];
    const b = automatic ? null : item.bounds;
    g.setNode(item.ref, {
      width: b?.width || size[0],
      height: b?.height || size[1],
      el,
      style: { ...view.style?.node, ...item.style },
    });
    if (b) pinned.push([item.ref, b]);
  }
  // Edges attached to relationships are positioned after the ordinary edges.
  for (const item of view.edges) {
    const r = links.get(item.ref);
    if (g.hasNode(r.source) && g.hasNode(r.target))
      g.setEdge(r.source, r.target, {}, r.id);
  }
  if (!g.nodeCount()) return g;
  layout(g);
  const fixed = new Set(pinned.map(([id]) => id));
  if (pinned.length) {
    const [id, b] = pinned[0],
      first = g.node(id);
    const dx = b.x + b.width / 2 - first.x,
      dy = b.y + b.height / 2 - first.y;
    for (const name of g.nodes()) {
      const n = g.node(name);
      n.x += dx;
      n.y += dy;
    }
    for (const [name, box] of pinned) {
      Object.assign(g.node(name), {
        x: box.x + box.width / 2,
        y: box.y + box.height / 2,
      });
    }
    const occupied = pinned.map(([id]) => g.node(id));
    for (const name of g.nodes()) {
      if (fixed.has(name)) continue;
      const n = g.node(name);
      for (const o of occupied.toSorted(
        (a, b) => a.x - a.width / 2 - (b.x - b.width / 2),
      )) {
        if (
          Math.abs(o.x - n.x) < (o.width + n.width) / 2 + 8 &&
          Math.abs(o.y - n.y) < (o.height + n.height) / 2 + 8
        )
          n.x = o.x + (o.width + n.width) / 2 + 64;
      }
      occupied.push(n);
    }
  }
  g.graph().useRoutes = !pinned.length;
  return g;
}

function boundary(n, towards) {
  if (!n.width) return n;
  const dx = towards.x - n.x,
    dy = towards.y - n.y;
  const k =
    n.el.group === "connector"
      ? Math.hypot(dx, dy) / 12
      : Math.max((Math.abs(dx) * 2) / n.width, (Math.abs(dy) * 2) / n.height);
  return { x: n.x + dx / (k || 1), y: n.y + dy / (k || 1) };
}

function midpoint(points) {
  const distances = points
    .slice(1)
    .map((p, i) => Math.hypot(p.x - points[i].x, p.y - points[i].y));
  let remaining = distances.reduce((a, b) => a + b, 0) / 2;
  for (const [i, d] of distances.entries()) {
    if (d && remaining <= d) {
      const a = points[i],
        b = points[i + 1],
        f = remaining / d;
      return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f };
    }
    remaining -= d;
  }
  return points[0];
}

function shape(n) {
  const { width: w, height: h, el } = n;
  if (el.group === "motivation")
    return (
      "M8 0H" +
      (w - 8) +
      "L" +
      w +
      " 8V" +
      (h - 8) +
      "L" +
      (w - 8) +
      " " +
      h +
      "H8L0 " +
      (h - 8) +
      "V8Z"
    );
  const radius =
    /(Process|Service|Event|Interaction|Function|WorkPackage|Capability|ValueStream|CourseOfAction)$/.test(
      el.type,
    )
      ? 13
      : 2;
  return (
    "M" +
    radius +
    " 0H" +
    (w - radius) +
    "Q" +
    w +
    " 0 " +
    w +
    " " +
    radius +
    "V" +
    (h - radius) +
    "Q" +
    w +
    " " +
    h +
    " " +
    (w - radius) +
    " " +
    h +
    "H" +
    radius +
    "Q0 " +
    h +
    " 0 " +
    (h - radius) +
    "V" +
    radius +
    "Q0 0 " +
    radius +
    " 0Z"
  );
}

function drawNode(group, n) {
  const { el, style, width: w, height: h } = n;
  const [fill, border, fg] = palette[el.group];
  group.attr(
    "transform",
    "translate(" + (n.x - w / 2) + "," + (n.y - h / 2) + ")",
  );
  if (el.group === "connector") {
    group
      .append("circle")
      .attr("class", "shape")
      .attr("cx", w / 2)
      .attr("cy", h / 2)
      .attr("r", 12)
      .attr("stroke", ink)
      .attr("stroke-width", 2)
      .attr("fill", el.type === "AndJunction" ? ink : "white");
    return;
  }
  const face = group
    .append("path")
    .attr("class", "shape")
    .attr("d", shape(n))
    .attr("stroke-width", 1.5)
    .attr("stroke", color(style.stroke, border))
    .attr("fill", color(style.fill, fill));
  if (el.type === "Grouping") face.attr("stroke-dasharray", "6 4");
  const scale = Math.min(1, w / 218, h / 88);
  const inner = group
    .append("g")
    .attr(
      "transform",
      "translate(0," + (h - 88 * scale) / 2 + ") scale(" + scale + ")",
    );
  const width = w / scale;
  inner
    .append("path")
    .attr("d", glyph(el.type))
    .attr("transform", "translate(" + (width - 39) + ",11)")
    .attr("stroke", fg)
    .attr("stroke-width", 1.7)
    .attr("stroke-linejoin", "round")
    .attr("stroke-linecap", "round")
    .attr("fill", "none");
  const type = fmt(el.type);
  inner
    .append("text")
    .attr("x", 16)
    .attr("y", 26)
    .attr("font-weight", 550)
    .attr("font-size", Math.min(12.5, (width - 60) / (type.length * 0.57)))
    .attr("fill", fg)
    .text(type);
  const name = el.name || el.id;
  const lines = [];
  let size;
  // Try progressively smaller type before truncating a label in fixed bounds.
  for (size of [16.5, 15, 12.5]) {
    const limit = Math.floor((width - 32) / (size * 0.6));
    lines.length = 0;
    for (const word of name.split(/\s+/)) {
      if (lines.length && lines.at(-1).length + word.length + 1 <= limit)
        lines[lines.length - 1] += " " + word;
      else lines.push(word);
    }
    const rows = size === 16.5 ? 1 : size === 15 ? 2 : 3;
    if (lines.length <= rows && lines.every((line) => line.length <= limit))
      break;
    if (rows === 3) {
      if (lines.length > rows)
        lines.splice(2, Infinity, lines.slice(2).join(" "));
      lines.forEach((line, i) => {
        lines[i] = short(line, limit);
      });
    }
  }
  lines.forEach((s, i) =>
    inner
      .append("text")
      .attr("x", 16)
      .attr(
        "y",
        lines.length === 3
          ? 44 + i * 17
          : lines.length === 1
            ? 59
            : 51 + i * 19,
      )
      .attr("font-weight", 650)
      .attr("font-size", size)
      .attr("fill", color(style.color, "#18293a"))
      .text(s),
  );
}

export function marker(defs, name, stroke, prefix) {
  if (!name) return null;
  const id = prefix + name + stroke.slice(1);
  if (!defs.select("#" + id).empty()) return "url(#" + id + ")";
  const [d, x, fill] = marks[name];
  defs
    .append("marker")
    .attr("id", id)
    .attr("markerWidth", 16)
    .attr("markerHeight", 16)
    .attr("refX", x)
    .attr("refY", 7)
    .attr("markerUnits", "userSpaceOnUse")
    .attr("orient", "auto-start-reverse")
    .attr("overflow", "visible")
    .append("path")
    .attr("d", d)
    .attr("stroke", stroke)
    .attr("stroke-width", 1.6)
    .attr("fill", fill || stroke);
  return "url(#" + id + ")";
}

export function line(group, defs, r, d, stroke, prefix = "edge") {
  const [start, end, dash] = lineStyle(r);
  group
    .append("path")
    .attr("class", "wire")
    .attr("d", d)
    .attr("stroke", stroke)
    .attr("stroke-width", 1.8)
    .attr("fill", "none")
    .attr("stroke-linejoin", "round")
    .attr("marker-start", marker(defs, start, stroke, prefix))
    .attr("marker-end", marker(defs, end, stroke, prefix))
    .attr("stroke-dasharray", dash || null);
}

export function render(
  svg,
  data,
  view,
  { automatic = false, labels = true, onSelect = () => {} } = {},
) {
  svg.selectAll("*").remove();
  const defs = svg.append("defs");
  const stage = svg
    .append("g")
    .attr("class", "stage")
    .attr("font-family", "Inter, Arial, sans-serif");
  const edges = stage.append("g"),
    nodes = stage.append("g");
  const graph = place(data, view, automatic);
  const rels = new Map(data.relationships.map((r) => [r.id, r]));
  const centers = new Map(),
    extents = [];
  const extent = (p, w = 0, h = 0) =>
    extents.push([p.x - w / 2, p.y - h / 2, p.x + w / 2, p.y + h / 2]);
  function interactive(parent, obj) {
    const label = (obj.name || obj.id) + " · " + fmt(obj.type);
    const group = parent
      .append("g")
      .attr("class", "item")
      .attr("data-id", obj.id)
      .attr("role", "button")
      .attr("tabindex", 0)
      .attr("aria-label", label)
      .on("click", (ev) => {
        ev.stopPropagation();
        onSelect(obj);
      })
      .on("keydown", (ev) => {
        if (["Enter", " "].includes(ev.key)) {
          ev.preventDefault();
          onSelect(obj);
        }
      });
    group.append("title").text(label);
    return group;
  }
  const positions = Object.create(null);
  for (const id of graph.nodes()) {
    const n = graph.node(id);
    extent(n, n.width, n.height);
    positions[id] = {
      x: n.x - n.width / 2,
      y: n.y - n.height / 2,
      width: n.width,
      height: n.height,
    };
    drawNode(interactive(nodes, n.el), n);
  }
  let pending = [...view.edges];
  while (pending.length) {
    const next = [];
    for (const item of pending) {
      const r = rels.get(item.ref);
      const a = graph.node(r.source) || centers.get(r.source),
        b = graph.node(r.target) || centers.get(r.target);
      if (!a || !b) {
        next.push(item);
        continue;
      }
      const route =
        graph.graph().useRoutes && graph.edge(r.source, r.target, r.id)?.points;
      let via =
        !automatic && item.bendpoints?.length
          ? item.bendpoints
          : route
            ? route.slice(1, -1)
            : [];
      if (a === b && !via.length)
        via = [
          { x: a.x + a.width, y: a.y - 64 },
          { x: a.x + a.width, y: a.y + 64 },
        ];
      const points = [
        boundary(a, via[0] || b),
        ...via,
        boundary(b, via.at(-1) || a),
      ];
      points.forEach((p) => extent(p));
      const middle = midpoint(points);
      centers.set(r.id, middle);
      const group = interactive(edges, r);
      const d = "M" + points.map((p) => p.x + "," + p.y).join("L");
      group
        .append("path")
        .attr("d", d)
        .attr("fill", "none")
        .attr("stroke", "transparent")
        .attr("stroke-width", 16);
      line(
        group,
        defs,
        r,
        d,
        color(item.style?.stroke, color(view.style?.edge?.stroke, ink)),
      );
      let caption = r.label || r.strength || r.name || (labels ? r.type : "");
      if (caption) {
        const horizontal = Math.abs(a.y - b.y) < 34;
        const gap = Math.abs(a.x - b.x) - ((a.width || 0) + (b.width || 0)) / 2;
        if (horizontal && gap < 66) continue;
        const limit = horizontal ? Math.floor((gap - 50) / 6.8) : 31;
        if (horizontal && caption.length > limit && r.name === caption)
          caption = labels ? r.type : "";
        if (!caption) continue;
        caption = short(caption, Math.min(31, limit));
        const width = caption.length * 6.8 + 14;
        extent(middle, width, 22);
        group
          .append("rect")
          .attr("x", middle.x - width / 2)
          .attr("y", middle.y - 11)
          .attr("width", width)
          .attr("height", 22)
          .attr("rx", 5)
          .attr("fill", "#fff")
          .attr("stroke", "#e0e5ed");
        group
          .append("text")
          .attr("x", middle.x)
          .attr("y", middle.y + 4)
          .attr("text-anchor", "middle")
          .attr("font-weight", 500)
          .attr("font-size", 12)
          .attr("fill", ink)
          .text(caption);
      }
    }
    if (next.length === pending.length)
      throw Error("Circular edge references cannot be drawn.");
    pending = next;
  }
  if (!extents.length) return { stage, positions, box: [0, 0, 1, 1] };
  const minX = Math.min(...extents.map((p) => p[0])),
    minY = Math.min(...extents.map((p) => p[1]));
  return {
    stage,
    positions,
    box: [
      minX,
      minY,
      Math.max(...extents.map((p) => p[2])) - minX,
      Math.max(...extents.map((p) => p[3])) - minY,
    ],
  };
}
