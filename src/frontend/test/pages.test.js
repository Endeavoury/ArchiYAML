import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { runInNewContext } from "node:vm";
import { JSDOM } from "jsdom";
import { parse } from "yaml";
import { execFileSync } from "node:child_process";

for (const [path, project] of [
  ["google/", "google"],
  ["intelligence/", "intelligence"],
  ["features/"],
  ["how-it-works/"],
  ["documentation/"],
  ["cli/"],
]) {
  test(`branch Pages forwards ${path} deep links`, () => {
    const root = "https://example.org/ArchiYAML/";
    const url = new URL(root + path + "?lang=en#view/overview");
    const html = readFileSync("../../" + path + "index.html", "utf8");
    const { document } = new JSDOM(html, { url: url.href }).window;
    const target = root + "gh-pages/" + path;
    assert.equal(document.querySelector("a").href, target);
    let destination;
    const script = document.querySelector("script");
    runInNewContext(
      script.src
        ? readFileSync("../../site/forward.js", "utf8")
        : script.textContent,
      {
        document,
        URL,
        location: {
          search: url.search,
          hash: url.hash,
          replace: (href) => (destination = href),
        },
      },
    );
    assert.equal(destination, target + url.search + url.hash);

    const directory = "../../gh-pages/" + path;
    const page = new JSDOM(readFileSync(directory + "index.html", "utf8"));
    if (!project) {
      assert.ok(page.window.document.querySelector("main h1"));
      return;
    }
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
  common(window, folder);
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
    document.querySelector('nav a[href="#examples"]').click();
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
  for (const hash of ["", "#business", "#migration", "#examples"])
    assert.equal(home(hash).destination, undefined);
  assert.match(home("#features").destination, /features\/$/);
  assert.match(home("#start").destination, /getting-started.html$/);
});

const output = "../../gh-pages/";
function common(window, folder = output) {
  runInNewContext(readFileSync(folder + "site/common.js", "utf8"), {
    window,
    document: window.document,
    location: window.location,
    navigator: window.navigator,
    setTimeout: () => {},
  });
}

test("scrolling and reversing bring the corresponding illustration and chapter into focus", () => {
  const { document } = home();
  const window = document.defaultView;
  const story = document.querySelector(".story");
  const atlas = story.querySelector(".atlas");
  const svg = new JSDOM(readFileSync("../../site/architecture.svg", "utf8"), {
    contentType: "image/svg+xml",
  }).window.document;
  Object.defineProperty(atlas, "contentDocument", { value: svg });
  const media = { matches: false, addEventListener() {} };
  window.matchMedia = () => media;
  window.requestAnimationFrame = (fn) => fn();
  let step = 0;
  story.getBoundingClientRect = () => ({ top: -100 * step });
  Object.defineProperty(window.HTMLElement.prototype, "offsetHeight", {
    get: () => 700,
  });
  atlas.dispatchEvent(new window.Event("load"));
  const plates = [...svg.getElementById("plates").children].reverse();
  assert.equal(plates.length, 7);
  const names = [
    "motivation",
    "strategy",
    "migration",
    "business",
    "application",
    "technology",
    "physical",
  ];
  assert.deepEqual(
    [...story.querySelectorAll(".stops div")].map((e) => e.id),
    names,
  );
  for (step of [1, 2, 3, 4, 5, 6, 7, 3, 1]) {
    window.dispatchEvent(new window.Event("scroll"));
    assert.equal(
      story.querySelector("[aria-current]").hash,
      "#" + names[step - 1],
    );
    const current = [...story.querySelectorAll(".chapter")].filter(
      (c) => !c.inert,
    );
    assert.equal(current.length, 1);
    assert.equal(
      current[0].querySelector(".inspect").hash,
      "#" + names[step - 1],
    );
    assert.match(
      plates[step - 1].getAttribute("transform"),
      /translate\(360 372\)/,
    );
    assert.equal(plates[step - 1].getAttribute("opacity"), "1");
  }
  media.matches = true;
  step = 2.4;
  window.dispatchEvent(new window.Event("scroll"));
  assert.match(plates[1].getAttribute("transform"), /translate\(360 372\)/);
  step = 0;
  window.dispatchEvent(new window.Event("scroll"));
  assert.equal(svg.getElementById("labels").getAttribute("opacity"), "1");
});

function page(name, hash = "") {
  return new JSDOM(readFileSync(output + name + "/index.html", "utf8"), {
    url: "https://example.org/ArchiYAML/" + name + "/" + hash,
  }).window;
}

test("how it works shows both endpoint files, the relationship and its real view", async () => {
  const root = "../../docs/demo/delivery/";
  const model = parse(readFileSync(root + "architecture.yaml", "utf8"));
  const window = page("how-it-works", "#application");
  const { document } = window;
  let copied;
  window.navigator.clipboard = {
    writeText(text) {
      copied = text;
    },
  };
  common(window);
  assert.equal(
    document.querySelector(".example-view:not([hidden])").id,
    "application",
  );
  const choices = document.querySelectorAll(".layers a");
  assert.equal(choices.length, 7);
  for (const choice of choices) {
    window.location.hash = choice.hash;
    window.dispatchEvent(new window.HashChangeEvent("hashchange"));
    const panel = document.querySelector(".example-view:not([hidden])");
    assert.equal("#" + panel.id, choice.hash);
    const [source, relations, target, views] = [
      ...panel.querySelectorAll("pre code"),
    ].map((c) => parse(c.textContent));
    const [edge] = relations;
    assert.deepEqual(
      views[0],
      model.spec.views.find((v) => v.metadata.name === panel.id),
    );
    assert.deepEqual(
      edge,
      model.spec.relationships.find(
        (r) => r.metadata.name === views[0].spec.edges[0].ref,
      ),
    );
    for (const [file, ref] of [
      [source, edge.spec.source],
      [target, edge.spec.target],
    ]) {
      assert.deepEqual(
        file,
        parse(readFileSync(root + "elements/" + ref + ".yaml", "utf8")),
      );
      assert.ok(
        panel
          .querySelector(".diagram")
          .textContent.includes(file.metadata.title),
      );
    }
    panel.querySelector(".copy").click();
    assert.deepEqual(parse(copied), source);
  }
});

test("documentation indexes all tracked Markdown and links each page back to GitHub", () => {
  const window = page("documentation");
  common(window);
  const { document } = window;
  const files = execFileSync("git", ["ls-files", "-z", "*.md"], {
    cwd: "../..",
    encoding: "utf8",
  })
    .split("\0")
    .filter(Boolean);
  const cards = [...document.querySelectorAll(".catalog a")];
  assert.deepEqual(
    cards.map((a) => a.querySelector("small").textContent).sort(),
    files.sort(),
  );
  for (const card of cards) {
    const file = card.querySelector("small").textContent;
    const html = readFileSync(
      output + "documentation/" + card.getAttribute("href"),
      "utf8",
    );
    assert.ok(html.includes('class="markdown"'), file);
    assert.ok(
      html.includes(
        'href="https://github.com/Endeavoury/ArchiYAML/blob/master/' +
          file +
          '"',
      ),
      file,
    );
  }
  const input = document.querySelector("input");
  for (const [query, count] of [
    ["docs/kinds/Serving", 1],
    ["nothing-like-this", 0],
    ["", files.length],
  ]) {
    input.value = query;
    input.dispatchEvent(new window.Event("input"));
    assert.equal(cards.filter((a) => !a.hidden).length, count);
  }
});
