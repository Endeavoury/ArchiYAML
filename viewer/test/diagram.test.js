import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";
import { select } from "d3-selection";
import { render } from "../web/diagram.js";
import { glyph, lineStyle, relationshipTypes } from "../web/notation.js";

const json = (file) => JSON.parse(readFileSync(file, "utf8"));
const kinds = json("../kinds.json"),
  orders = json("../tests/fixtures/orders.json");
const root = () =>
  select(new JSDOM("<svg></svg>").window.document.querySelector("svg"));

test("notation covers the catalog", () => {
  for (const item of Object.values(kinds)) {
    if (item.category === "element") assert.ok(glyph(item.kind), item.kind);
    if (item.category === "relationship")
      assert.ok(relationshipTypes.includes(item.kind));
  }
  assert.deepEqual(lineStyle({ type: "Access", accessMode: "read" }), [
    "open",
    null,
    "3 4",
  ]);
  assert.deepEqual(lineStyle({ type: "Access", accessMode: "readWrite" }), [
    "open",
    "open",
    "3 4",
  ]);
  assert.equal(lineStyle({ type: "Association", directed: true })[1], "open");
});

test("all eleven connectors and two junctions render", () => {
  const elements = ["AndJunction", "OrJunction"].map((type, i) => ({
    type,
    id: "j" + i,
    group: "connector",
  }));
  const relationships = relationshipTypes.map((type) => ({
    type,
    id: type,
    source: "j0",
    target: "j1",
  }));
  const svg = root();
  render(
    svg,
    { elements, relationships },
    {
      nodes: elements.map((n) => ({ ref: n.id })),
      edges: relationships.map((r) => ({ ref: r.id })),
    },
  );
  assert.equal(svg.selectAll(".wire").size(), 11);
  assert.equal(svg.selectAll("circle").size(), 2);
  assert.doesNotMatch(svg.node().outerHTML, /NaN|undefined/);
});

test("bounds, bends, styles, safe text and associations to relationships", () => {
  const data = structuredClone(orders),
    view = data.views[0],
    svg = root();
  data.elements[0].name = "<script>alert(1)</script>";
  view.nodes[0].bounds = { x: 22, y: 7, width: 180, height: 75 };
  view.nodes[0].style = { fill: "#dec" };
  view.edges[0].bendpoints = [{ x: 100, y: 160 }];
  data.relationships.push({
    id: "assoc",
    type: "Association",
    source: "tracking",
    target: "supports",
  });
  view.edges.unshift({ ref: "assoc" });
  render(svg, data, view);
  assert.equal(svg.select(".shape").attr("fill"), "#dec");
  assert.equal(
    svg.select('[data-id="fulfill"]').attr("transform"),
    "translate(22,7)",
  );
  assert.equal(svg.selectAll(".wire").size(), 2);
  assert.match(svg.select(".wire").attr("d"), /100,160/);
  assert.equal(svg.selectAll("script").size(), 0);
  render(svg, data, view, { automatic: true });
  assert.notEqual(
    svg.select('[data-id="fulfill"]').attr("transform"),
    "translate(22,7)",
  );
});

test("viewer loads, searches, inspects, switches views and toggles labels", async () => {
  const data = structuredClone(orders);
  data.views.push({
    id: "single",
    name: "Inventory",
    nodes: [{ ref: "tracking" }],
    edges: [],
  });
  const { window } = new JSDOM(readFileSync("web/index.html", "utf8"));
  const { document } = window;
  Object.assign(globalThis, {
    document,
    window,
    Option: window.Option,
    SVGElement: window.SVGElement,
    ResizeObserver: class {
      observe() {}
    },
    fetch: async (path) => ({
      ok: true,
      json: async () =>
        path === "/api/projects"
          ? ["orders.yaml"]
          : { data, kinds, warnings: [] },
    }),
  });
  const $ = (s) => document.querySelector(s);
  Object.defineProperties($("#map"), {
    clientWidth: { value: 1024 },
    clientHeight: { value: 600 },
  });
  await import("../web/main.js");
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal($("#title").textContent, "Business support");
  assert.equal(document.querySelectorAll(".shape").length, 2);
  $(".item").dispatchEvent(new window.MouseEvent("click", { bubbles: true }));
  assert.equal($("#details").hidden, false);
  $("#labels").click();
  assert.equal($("#map rect"), null);
  $("#views button:last-child").click();
  assert.equal(document.querySelectorAll(".shape").length, 1);
  $("#search").value = "tracking";
  $("#search").dispatchEvent(new window.Event("input"));
  assert.equal($("#elementCount").textContent, "1");
});

test("view colors, edge overrides and fill sanitization", () => {
  const view = structuredClone(orders.views[0]),
    svg = root();
  view.style = { node: { fill: "#abc" }, edge: { stroke: "#506070" } };
  render(svg, orders, view);
  assert.equal(svg.select(".wire").attr("stroke"), "#506070");
  assert.equal(svg.select(".shape").attr("fill"), "#abc");
  view.edges[0].style = { stroke: "#112233" };
  view.nodes[0].style = { fill: "url(https://example.org/test)" };
  render(svg, orders, view);
  assert.equal(svg.select(".wire").attr("stroke"), "#112233");
  assert.doesNotMatch(svg.node().outerHTML, /example.org/);
});

test("every intelligence view renders its selected nodes and links", () => {
  const model = json("../examples/intelligence.json");
  for (const view of model.views) {
    const svg = root();
    render(svg, model, view);
    assert.equal(svg.selectAll(".shape").size(), view.nodes.length, view.id);
    assert.equal(svg.selectAll(".wire").size(), view.edges.length, view.id);
    assert.doesNotMatch(svg.node().outerHTML, /NaN|undefined/, view.id);
  }
});
