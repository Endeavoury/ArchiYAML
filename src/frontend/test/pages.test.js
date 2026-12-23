import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { runInNewContext } from "node:vm";
import { JSDOM } from "jsdom";

for (const [path, project] of [
  ["", "google"],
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
    const model = JSON.parse(readFileSync(directory + "model.json", "utf8"));
    assert.equal(model.data.model.id, project);
  });
}
