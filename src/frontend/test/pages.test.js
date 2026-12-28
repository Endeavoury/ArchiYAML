import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { runInNewContext } from "node:vm";
import { JSDOM } from "jsdom";

for (const [path, project] of [
  ["google/", "google"],
  ["intelligence/", "intelligence"],
]) {
  test(`branch Pages forwards ${project} deep links to the release demo`, () => {
    const root = "https://example.org/ArchiYAML/";
    const url = new URL(root + path + "?lang=en#view/overview");
    const html = readFileSync("../../" + path + "index.html", "utf8");
    const { document } = new JSDOM(html, { url: url.href }).window;
    const target = root + "gh-pages/" + path;
    assert.equal(document.querySelector("a").href, target);
    let destination;
    runInNewContext(document.querySelector("script").textContent, {
      document,
      URL,
      location: {
        search: url.search,
        hash: url.hash,
        replace: (href) => (destination = href),
      },
    });
    assert.equal(destination, target + url.search + url.hash);

    const directory = "../../gh-pages/" + path;
    const page = new JSDOM(readFileSync(directory + "index.html", "utf8"));
    assert.equal(page.window.document.body.dataset.project, project + ".yaml");
    const { document: viewer } = page.window;
    const examples = JSON.parse(viewer.body.dataset.examples);
    assert.deepEqual(
      examples.map((e) => new URL(e.href, target).href),
      [root + "gh-pages/google/", root + "gh-pages/intelligence/"],
    );
    assert.equal(viewer.querySelector("script").src, "../main.js");
    assert.equal(
      viewer.querySelector('link[rel="stylesheet"]').href,
      "../styles.css",
    );
    const model = JSON.parse(readFileSync(directory + "model.json", "utf8"));
    assert.equal(model.data.model.id, project);
  });
}

function home(hash = "", folder = "../../") {
  const url = new URL("https://example.org/ArchiYAML/?lang=en" + hash);
  const { window } = new JSDOM(readFileSync(folder + "index.html", "utf8"), {
    url: url.href,
  });
  let destination;
  runInNewContext(readFileSync(folder + "site/home.js", "utf8"), {
    window,
    document: window.document,
    navigator: window.navigator,
    URL,
    location: {
      href: url.href,
      search: url.search,
      hash: url.hash,
      replace: (href) => (destination = href),
    },
  });
  return { document: window.document, destination };
}

test("both hosting modes open a product page with two live examples", () => {
  for (const folder of ["../../", "../../gh-pages/"]) {
    const { document, destination } = home("#examples", folder);
    assert.equal(destination, undefined);
    assert.match(document.title, /ArchiYAML/);
    assert.deepEqual(
      [...document.querySelectorAll("#examples a")].map((a) =>
        a.getAttribute("href"),
      ),
      ["google/#view/overview", "intelligence/#view/overview"],
    );
    for (const link of document.querySelectorAll('a[href^="#"]'))
      assert.ok(document.getElementById(link.hash.slice(1)), link.href);
    for (const asset of document.querySelectorAll("img,script,link,use")) {
      const file = (
        asset.getAttribute("src") || asset.getAttribute("href")
      ).split("#")[0];
      assert.ok(readFileSync(folder + file).length, file);
    }
    const style = document.createElement("style");
    style.textContent = readFileSync(folder + "site/home.css", "utf8");
    document.head.append(style);
    const button = document.getElementById("menu");
    const { getComputedStyle } = document.defaultView;
    assert.equal(getComputedStyle(button).display, "none");
    assert.equal(
      getComputedStyle(document.querySelector("nav")).display,
      "flex",
    );
    button.click();
    assert.equal(button.getAttribute("aria-expanded"), "true");
    document.querySelector("nav a").click();
    assert.equal(button.getAttribute("aria-expanded"), "false");
  }
});

test("old Google bookmarks preserve both the query and the diagram selection", () => {
  for (const hash of [
    "#view/retry",
    "#overview",
    "#element/worker?view=retry",
    "#relationship/send?view=retry",
  ]) {
    assert.equal(
      home(hash).destination,
      "https://example.org/ArchiYAML/google/?lang=en" + hash,
    );
  }
  for (const hash of ["", "#features", "#start"])
    assert.equal(home(hash).destination, undefined);
});

test("the walkthrough renders the four real order relationships and endpoints", () => {
  const yaml = readFileSync("../../docs/demo/orders.yaml", "utf8");
  const { document } = home();
  const levels = document.querySelectorAll(".switch button");
  assert.equal(levels.length, 4);
  for (const level of levels) {
    level.click();
    assert.equal(document.querySelector(".switch [aria-pressed=true]"), level);
    const [id, type, source, target] = [
      ...document.querySelectorAll(".editor code span"),
    ].map((s) => s.textContent);
    assert.ok(
      yaml.includes(
        `{id: ${id}, type: ${type}, source: ${source}, target: ${target}}`,
      ),
    );
    assert.equal(document.querySelector(".connector").textContent, type);
    document.querySelectorAll(".node").forEach((node, i) => {
      const group = node.classList[1];
      const kind = node.querySelector("small").textContent;
      const name = node.querySelector("strong").textContent;
      assert.ok(
        yaml.includes(
          `{id: ${[source, target][i]}, group: ${group}, type: ${kind}, name: ${name}}`,
        ),
      );
    });
  }
});
