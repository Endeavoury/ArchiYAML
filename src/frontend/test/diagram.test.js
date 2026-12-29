import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { JSDOM } from "jsdom";
import { select } from "d3-selection";
import { render } from "../web/diagram.js";
import { glyph, lineStyle, relationshipTypes } from "../web/notation.js";

const json = (file) => JSON.parse(readFileSync(file, "utf8"));
const kinds = json("../contract/kinds.json"),
  orders = json("../../tests/fixtures/orders.json");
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

async function mount(t, data, published = false, options = {}) {
  const { window } = new JSDOM(
    readFileSync("dist/build/browser/index.html", "utf8"),
    {
      url: published
        ? (published.url ?? "https://example.org/ArchiYAML/#enterprise")
        : "http://localhost/",
      pretendToBeVisual: true,
      runScripts: "outside-only",
    },
  );
  t.after(() => window.close());
  const { document } = window;
  if (published) {
    document.body.dataset.project = published.project ?? "orders.yaml";
    if (published.examples)
      document.body.dataset.examples = JSON.stringify(published.examples);
  }
  window.HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  window.structuredClone = structuredClone;
  window.ResizeObserver = class {
    observe() {}
    disconnect() {}
  };
  window.fetch = async (path) => {
    if (published)
      assert.equal(
        path,
        published.examples
          ? "https://example.org/ArchiYAML/model.json"
          : "./model.json",
      );
    return {
      ok: true,
      json: async () =>
        path === "/api/projects"
          ? ["orders.yaml"]
          : { data, kinds, warnings: [], ...options },
    };
  };
  Object.defineProperties(window.SVGElement.prototype, {
    clientWidth: { value: 1024 },
    clientHeight: { value: 600 },
  });
  const settle = () =>
    new Promise((resolve) =>
      window.requestAnimationFrame(() => window.requestAnimationFrame(resolve)),
    );
  window.eval(readFileSync("dist/build/browser/main.js", "utf8"));
  await settle();
  assert.equal(
    document.querySelector("dialog").open,
    false,
    document.querySelector("dialog").textContent,
  );
  return { window, document, $: (s) => document.querySelector(s), settle };
}

test("viewer loads, searches, inspects, switches views and toggles labels", async (t) => {
  const data = structuredClone(orders);
  data.views.push({
    id: "single",
    name: "Inventory",
    nodes: [{ ref: "tracking" }],
    edges: [],
  });
  const { window, document, $, settle } = await mount(t, data, false);
  assert.equal($("#title").textContent.trim(), "Business support");
  assert.equal(document.querySelectorAll(".shape").length, 2);
  $(".item").dispatchEvent(new window.MouseEvent("click", { bubbles: true }));
  await settle();
  assert.equal($("#details").hidden, false);
  $("#labels").click();
  await settle();
  assert.equal($("#labels").getAttribute("aria-pressed"), "false");
  assert.equal($("#map rect"), null);
  $("#legend").click();
  await settle();
  assert.equal(document.querySelectorAll("dialog .legendRow svg").length, 11);
  $("dialog").open = false;
  document.querySelectorAll("#views .view-link")[1].click();
  await settle();
  assert.equal(document.querySelectorAll(".shape").length, 1);
  $("#search").value = "tracking";
  $("#search").dispatchEvent(new window.Event("input"));
  await settle();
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

function layeredModel() {
  const data = structuredClone(orders);
  data.views = ["enterprise", "domain", "solution", "system"].map(
    (architecture, index) => ({
      ...data.views[0],
      id: architecture,
      name: architecture,
      metadata: { labels: { architecture } },
      edges: index ? data.views[0].edges : [],
    }),
  );
  return data;
}

test("every supplied view renders its selected nodes and links", () => {
  const model = process.env.ARCHIYAML_TEST_MODEL
    ? json(process.env.ARCHIYAML_TEST_MODEL)
    : layeredModel();
  for (const view of model.views) {
    const svg = root();
    render(svg, model, view);
    assert.equal(svg.selectAll(".shape").size(), view.nodes.length, view.id);
    assert.equal(svg.selectAll(".wire").size(), view.edges.length, view.id);
    assert.doesNotMatch(svg.node().outerHTML, /NaN|undefined/, view.id);
  }
});

test("the published example picker selects the current model and follows the other link", async (t) => {
  const examples = [
    {
      name: "Google",
      file: "google.yaml",
      href: "view/enterprise/#enterprise",
    },
    {
      name: "US Intelligence",
      file: "intelligence.yaml",
      href: "view/enterprise/#domain",
    },
  ];
  for (const [current, other] of [
    [0, 1],
    [1, 0],
  ]) {
    const { window, $ } = await mount(t, layeredModel(), {
      project: examples[current].file,
      url: "https://example.org/ArchiYAML/view/enterprise/#element/tracking",
      examples,
    });
    const picker = $('#projects[aria-label="Switch example"]');
    assert.equal(
      $('a[aria-label="ArchiYAML home"]').href,
      "https://example.org/",
    );
    assert.equal(picker.value, examples[current].file);
    assert.deepEqual(
      [...picker.options].map((option) => option.textContent.trim()),
      ["Google", "US Intelligence"],
    );
    assert.equal(
      window.location.pathname + window.location.hash,
      "/ArchiYAML/view/enterprise/#element/tracking",
    );
    picker.value = examples[other].file;
    picker.dispatchEvent(new window.Event("change"));
    assert.equal(
      window.location.hash,
      "#" + examples[other].href.split("#")[1],
    );
    assert.equal(picker.value, examples[current].file);
  }
});

test("published views navigate between architecture levels without an API", async (t) => {
  const data = layeredModel();
  const { window, document, $, settle } = await mount(t, data, true);
  assert.equal($("#projects"), null);
  assert.equal($('a[aria-label="ArchiYAML home"]'), null);
  assert.deepEqual(
    [...document.querySelectorAll("#views .summary span")].map(
      (e) => e.textContent,
    ),
    ["Enterprise", "Domain", "Solution", "System"],
  );
  assert.equal(document.querySelectorAll(".shape").length, 2);
  $('#map [data-id="tracking"]').dispatchEvent(
    new window.MouseEvent("click", { bubbles: true }),
  );
  await settle();
  const otherView = $("#content a.other-view");
  assert.equal(new URL(otherView.href).hash, "#element/tracking?view=domain");
  otherView.click();
  await settle();
  assert.equal(window.location.hash, "#element/tracking?view=domain");
  const copied = [];
  Object.defineProperty(window.navigator, "clipboard", {
    value: { writeText: async (url) => copied.push(url) },
  });
  $("#shareView").click();
  $("#shareItem").click();
  window.location.hash = "#relationship/supports";
  await new Promise((resolve) =>
    window.addEventListener("hashchange", resolve, { once: true }),
  );
  await settle();
  assert.equal($("#content h3").textContent, "Order tracking → Fulfill order");
  $("#shareItem").click();
  assert.deepEqual(copied, [
    "https://example.org/ArchiYAML/#view/domain",
    "https://example.org/ArchiYAML/#element/tracking?view=domain",
    "https://example.org/ArchiYAML/#relationship/supports?view=domain",
  ]);
  assert.equal(
    $("#views .summary[aria-expanded=true] span").textContent,
    "Domain",
  );
  $("#search").value = "system";
  $("#search").dispatchEvent(new window.Event("input"));
  await settle();
  assert.equal($("#views .summary span").textContent, "System");
});

test("links round-trip views, elements and relationships by stable ID", async () => {
  const { linkFor, resolveLink } = await import("../web/links.js");
  const data = layeredModel();
  const views = data.views;
  const location = new URL("https://example.org/ArchiYAML/?unused=test");
  for (const view of views) {
    assert.equal(resolveLink("#" + view.id, data, views).view, view);
    const link = new URL(linkFor(location, null, view));
    assert.equal(link.hash, "#view/" + view.id);
    assert.equal(resolveLink(link.hash, data, views).view, view);
    for (const item of [...data.elements, ...data.relationships]) {
      if (![...view.nodes, ...view.edges].some((r) => r.ref === item.id))
        continue;
      const target = new URL(
        linkFor(location, "orders & stock.yaml", view, item),
      );
      assert.equal(target.searchParams.get("project"), "orders & stock.yaml");
      assert.deepEqual(resolveLink(target.hash, data, views), { view, item });
    }
  }
  assert.equal(
    resolveLink("#element/tracking", data, views).view.id,
    "enterprise",
  );
  assert.equal(
    resolveLink("#relationship/supports?view=absent", data, views).view.id,
    "domain",
  );
  for (const hash of [
    "#view/tracking",
    "#element/missing",
    "#relationship/tracking",
    "#other/tracking",
  ]) {
    assert.throws(() => resolveLink(hash, data, views));
  }
});

test("long element names wrap across lines without losing words", () => {
  const data = structuredClone(orders);
  const title = "International Distribution and Fulfillment Center";
  data.elements[0].name = title;
  const svg = root();
  render(svg, data, data.views[0]);
  const labels = svg
    .selectAll('[data-id="' + data.elements[0].id + '"] text')
    .nodes();
  assert.equal(
    labels
      .slice(1)
      .map((n) => n.textContent)
      .join(" "),
    title,
  );
});

test("viewer displays project disclaimers and clickable sources", async (t) => {
  const data = structuredClone(orders);
  data.model.properties = { disclaimer: "Fictional example." };
  const link = { title: "Reference document", url: "https://example.org/doc" };
  data.elements.find((e) => e.id === "tracking").metadata = { links: [link] };
  const { window, $, settle } = await mount(t, data, false);
  assert.match(
    $("archy-viewer > .disclaimer:first-child").textContent,
    /Fictional example/,
  );
  $('#map [data-id="tracking"]').dispatchEvent(
    new window.MouseEvent("click", { bubbles: true }),
  );
  await settle();
  assert.equal($("#details a.source").href, link.url);
  assert.equal($("#details a.source").textContent.trim(), link.title);
  assert.ok(!$("#details").textContent.includes(link.url));
});

test("connections open the neighbor in a view showing the relationship", async (t) => {
  const data = structuredClone(orders);
  data.views.unshift({
    id: "single",
    name: "One service",
    nodes: [{ ref: "tracking" }],
    edges: [],
  });
  const { window, $, settle } = await mount(t, data, false);
  $('#map [data-id="tracking"]').dispatchEvent(
    new window.MouseEvent("click", { bubbles: true }),
  );
  await settle();
  assert.match($(".connection").textContent, /Serving/);
  const link = $(".connection a");
  assert.equal(new URL(link.href).hash, "#element/fulfill?view=overview");
  link.click();
  await settle();
  assert.equal($("#title").textContent.trim(), "Business support");
  assert.equal($("#content h3").textContent, "Fulfill order");
  assert.match($(".connection").textContent, /Order tracking/);
});

test("a relationship links to both endpoints in its view", async (t) => {
  const { window, document, $, settle } = await mount(
    t,
    structuredClone(orders),
  );
  $('#map [data-id="supports"]').dispatchEvent(
    new window.MouseEvent("click", { bubbles: true }),
  );
  await settle();
  const endpoints = document.querySelectorAll("#content .connection");
  assert.equal(endpoints.length, 2);
  assert.match(endpoints[0].textContent, /Order tracking.*Source/s);
  assert.match(endpoints[1].textContent, /Fulfill order.*Target/s);
  endpoints[1].querySelector("a").click();
  await settle();
  assert.equal($("#content h3").textContent, "Fulfill order");
});

test("search finds views by ArchiMate viewpoint", async (t) => {
  const data = structuredClone(orders);
  data.views[0].viewpoint = "Application Cooperation";
  const { window, $, settle } = await mount(t, data);
  $("#search").value = "application cooperation";
  $("#search").dispatchEvent(new window.Event("input"));
  await settle();
  assert.equal($("#viewCount").textContent, "1");
  assert.match($("#views .view-link").textContent, /Business support/);
});

test("shared workspace saves the current layout with a revision and token", async (t) => {
  const { window, document, $, settle } = await mount(t, orders, false, {
    revision: 1,
    editable: true,
    chat: true,
  });
  assert.match(document.body.textContent, /Ask AI/);
  $('.item[data-id="tracking"]').dispatchEvent(
    new window.MouseEvent("click", { bubbles: true }),
  );
  await settle();
  const token = $('input[type="password"]');
  token.value = "demo";
  token.dispatchEvent(new window.Event("input"));
  await settle();
  const requests = [];
  const fetch = window.fetch;
  window.fetch = async (path, options) => {
    if (path === "/api/workspace/layout") {
      requests.push(options);
      return { ok: true, json: async () => ({ revision: 2 }) };
    }
    return fetch(path, options);
  };
  [...document.querySelectorAll("details button")]
    .find((b) => b.textContent.trim() === "Right")
    .click();
  await settle();
  assert.equal(requests[0].headers.Authorization, "Bearer demo");
  const payload = JSON.parse(requests[0].body);
  assert.equal(payload.revision, 1);
  assert.equal(payload.view, "overview");
  assert.equal(payload.bounds.tracking.width, 218);
  assert.ok(Number.isFinite(payload.bounds.tracking.x));
});

test("quality report opens affected elements and chat cites the current view", async (t) => {
  const { window, $, settle } = await mount(t, orders, false, { chat: true });
  window.HTMLDialogElement.prototype.close = function () {
    this.open = false;
  };
  window.fetch = async (path, options) => {
    if (path.endsWith("/quality"))
      return {
        ok: true,
        json: async () => ({
          counts: { elements: 2, relationships: 1, views: 1 },
          missingOwner: ["tracking"],
          missingDescription: [],
          orphans: [],
          unchecked: [],
          violations: [],
        }),
      };
    assert.ok(path.endsWith("/chat"));
    assert.deepEqual(JSON.parse(options.body), {
      view: "overview",
      question: "Which process?",
    });
    return {
      ok: true,
      json: async () => ({
        answer: "Fulfill order",
        ids: ["fulfill"],
        warnings: [],
      }),
    };
  };
  $('button[aria-label="Quality"]').click();
  await settle();
  assert.match($("dialog").textContent, /Ownership 50%/);
  $("dialog details button").click();
  await settle();
  assert.equal($(".item.selected").dataset.id, "tracking");
  $('button[aria-label="Ask AI"]').click();
  await settle();
  const field = $('input[aria-label="Question"]');
  field.value = "Which process?";
  field.dispatchEvent(new window.Event("input"));
  await settle();
  $("#dialogBody button").click();
  await settle();
  assert.match($("dialog").textContent, /Fulfill order/);
  $("#dialogBody button:last-child").click();
  await settle();
  assert.equal($(".item.selected").dataset.id, "fulfill");
});

test("the full SVG survives zoom and the PNG and PDF downloads use its bounds", async (t) => {
  const data = structuredClone(orders);
  data.views[0].nodes[0].bounds = { x: 1700, y: 20, width: 220, height: 80 };
  data.views[0].nodes[1].bounds = { x: 30, y: 20, width: 220, height: 80 };
  const { window, $, settle } = await mount(t, data);
  const files = [];
  window.Blob = Blob;
  window.URL.createObjectURL = (blob) => {
    files.push(blob);
    return "blob:mock";
  };
  window.URL.revokeObjectURL = () => {};
  window.HTMLAnchorElement.prototype.click = () => {};
  window.HTMLImageElement.prototype.decode = async () => {};
  const sizes = [];
  window.HTMLCanvasElement.prototype.getContext = () => ({
    fillRect() {},
    drawImage() {},
  });
  window.HTMLCanvasElement.prototype.toBlob = function (callback) {
    sizes.push(this.width);
    callback(
      new Blob(
        [
          Buffer.from(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
            "base64",
          ),
        ],
        { type: "image/png" },
      ),
    );
  };
  const choose = async (format) => {
    $("#export").click();
    await settle();
    assert.equal($("#export-formats").hidden, false);
    $(`#export-formats button[aria-label="${format}"]`).click();
    await settle();
    assert.equal($("#export-formats").hidden, true);
    assert.equal(window.document.activeElement, $("#export"));
  };
  await choose("SVG");
  const svg = await files[0].text();
  assert.match(svg, /Order tracking/);
  assert.match(svg, /Fulfill order/);
  assert.match(svg, /marker-end/);
  assert.ok(Number(svg.match(/width="([\d.]+)"/)[1]) > 1700);
  for (const format of ["png", "pdf"]) {
    await choose(format.toUpperCase());
    assert.equal(
      files.at(-1).type,
      format === "png" ? "image/png" : "application/pdf",
      $("dialog").textContent,
    );
  }
  assert.ok(sizes[0] > 3400 && sizes[0] === sizes[1]);
  assert.equal((await files.at(-1).text()).slice(0, 4), "%PDF");
});

test("Export lists all formats and dismisses without downloading", async (t) => {
  const { window, document, $, settle } = await mount(t, layeredModel(), true);
  const trigger = $("#export");
  assert.equal(trigger.textContent.trim(), "Export");
  assert.equal(trigger.getAttribute("aria-expanded"), "false");
  assert.deepEqual(
    [...document.querySelectorAll("#export-formats strong")].map(
      (e) => e.textContent,
    ),
    ["SVG", "PNG", "PDF"],
  );
  trigger.click();
  await settle();
  const first = $("#export-formats button");
  first.focus();
  first.dispatchEvent(
    new window.KeyboardEvent("keydown", { key: "Escape", bubbles: true }),
  );
  await settle();
  assert.equal(document.activeElement, trigger);
  assert.equal($("#export-formats").hidden, true);
  trigger.click();
  await settle();
  $("#search").focus();
  await settle();
  assert.equal(trigger.getAttribute("aria-expanded"), "false");
  trigger.click();
  await settle();
  document.body.click();
  await settle();
  assert.equal($("#export-formats").hidden, true);
});
