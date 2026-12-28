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
  ["demos/"],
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

function home(hash = "", folder = "../../", setup) {
  const url = new URL("https://example.org/ArchiYAML/?lang=en" + hash);
  const { window } = new JSDOM(readFileSync(folder + "index.html", "utf8"), {
    url: url.href,
  });
  let destination;
  common(window, folder);
  setup?.(window);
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
      if (!file) {
        const id = asset.getAttribute("href").slice(1);
        assert.ok(document.getElementById(id), id);
      } else assert.ok(readFileSync(folder + file).length, file);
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
    const demos = document.querySelector('nav a[href="demos/"]');
    demos.addEventListener("click", (event) => event.preventDefault());
    demos.click();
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

test("Demos is a standalone copy of the two homepage projects", () => {
  const { document } = home();
  const demos = page("demos").document;
  assert.equal(demos.querySelectorAll("main > *").length, 1);
  assert.equal(demos.querySelector("main .story"), null);
  assert.equal(demos.querySelectorAll("main a").length, 2);
  assert.equal(demos.querySelector("nav [aria-current]").textContent, "Demos");
  for (const selector of ["nav a[href='demos/']", ".secondary"]) {
    assert.equal(document.querySelector(selector).href, demos.URL);
  }
  for (const name of ["features", "how-it-works", "cli", "documentation"]) {
    const link = page(name).document.querySelector("nav a[href='../demos/']");
    assert.equal(link.href, demos.URL);
  }
  const projects = (doc) =>
    [...doc.querySelectorAll(".projects article")].map((article) => ({
      text: article.textContent.trim().replace(/\s+/g, " "),
      target: article.querySelector("a").href,
      image: article.querySelector("img").src,
    }));
  assert.deepEqual(projects(demos), projects(document));
});

function tour(hash = "") {
  const state = { position: 0, height: 480, artHeight: 420, target: "" };
  const names = [
    "main",
    "motivation",
    "strategy",
    "migration",
    "business",
    "application",
    "technology",
    "physical",
  ];
  const { document } = home(hash, output, (window) => {
    window.CSS = { supports: () => true };
    window.requestAnimationFrame = (fn) => fn();
    const story = window.document.querySelector(".story");
    story.getBoundingClientRect = () => ({
      top: -100 * state.position,
      bottom: 1160 - 100 * state.position,
    });
    window.HTMLElement.prototype.scrollIntoView = function () {
      state.target = this.id;
      state.position = names.indexOf(this.id);
    };
    Object.defineProperty(window.HTMLElement.prototype, "offsetHeight", {
      get() {
        return this.classList.contains("stops") ? 700 : 320;
      },
    });
    Object.defineProperty(window.HTMLElement.prototype, "clientHeight", {
      get: () => state.height,
    });
    Object.defineProperty(window.SVGElement.prototype, "clientHeight", {
      get: () => state.artHeight,
    });
  });
  const window = document.defaultView;
  const story = document.querySelector(".story");
  function fire(event) {
    window.dispatchEvent(new window.Event(event));
  }
  return { document, state, story, names, fire };
}

test("scrolling, reversing and skipping layers always settle on a complete scene", () => {
  const { story, state, names, fire } = tour();
  assert.deepEqual(
    [...story.querySelectorAll(".stops div")].map((e) => e.id),
    names.slice(1),
  );
  assert.equal(
    new Set(
      [...story.querySelectorAll("article .scene")].map((s) =>
        s.getAttribute("href"),
      ),
    ).size,
    7,
  );
  for (const step of [0, 0.3, 0.7, 1, 2.4, 2.51, 3, 4, 5, 6, 7, 10, 3, 1, 0]) {
    state.position = step;
    fire("scroll");
    const index = Math.min(7, Math.round(step));
    assert.equal(story.querySelectorAll("[aria-current]").length, 1);
    assert.equal(
      story.querySelector("[aria-current]").hash,
      "#" + names[index],
    );
    const current = [...story.querySelectorAll(".chapter")].filter(
      (c) => !c.inert,
    );
    assert.equal(current.length, 1);
    assert.ok(current[0].matches(".current"));
    assert.equal(
      current[0].querySelector(".atlas").getAttribute("viewBox"),
      "0 0 640 560",
    );
    if (index) {
      assert.equal(
        current[0].querySelector(".inspect").hash,
        "#" + names[index],
      );
      assert.ok(current[0].querySelector(".scene"));
    } else assert.ok(current[0].querySelector(".stack"));
  }
});

test("the stack loses one plate per layer and rebuilds on reverse scroll", () => {
  const { story, state, fire } = tour();
  for (const step of [0, 1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1, 0]) {
    state.position = step;
    fire("scroll");
    const stack = story.querySelector(".current .stack");
    const top = stack.querySelector(".scene");
    const art = story.querySelector(top.getAttribute("href"));
    assert.equal(art.querySelectorAll('use[href="#art-plane"]').length, 1);
    const sheets = [...stack.querySelectorAll('use[href="#art-sheet"]'), top];
    assert.equal(sheets.length, 8 - Math.max(1, step));
    assert.deepEqual(
      sheets.map((sheet) => Number(sheet.getAttribute("y"))),
      [168, 140, 112, 84, 56, 28, 0].slice(0, sheets.length),
    );
  }
});

test("deep links survive a resize and all chapters remain readable without enough space to pin", () => {
  const { story, state, names, fire } = tour("#migration");
  assert.equal(state.target, "migration");
  assert.equal(
    story.querySelector(".current h2").textContent,
    "Implementation & Migration",
  );
  for (const [height, artHeight] of [
    [290, 420],
    [480, 90],
  ]) {
    state.height = height;
    state.artHeight = artHeight;
    fire("resize");
    assert.ok(!story.classList.contains("playing"));
    assert.equal(story.querySelector(".stops"), null);
    assert.deepEqual(
      [...story.querySelectorAll("article")].map((c) => c.id),
      names.slice(1),
    );
    for (const chapter of story.querySelectorAll(".chapter")) {
      assert.equal(chapter.inert, false);
      assert.ok(chapter.querySelector(".atlas"));
    }
    state.artHeight = 420;
    state.height = 480;
    fire("resize");
    assert.ok(story.classList.contains("playing"));
    assert.equal(story.querySelector(".current .inspect").hash, "#migration");
  }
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

test("documentation follows the model catalog and preserves expanded topics while searching", () => {
  const window = page("documentation", "#relationships");
  common(window);
  const { document } = window;
  const library = document.querySelector(".library");
  assert.deepEqual(
    [...library.querySelectorAll("section h2")].map((h) => h.textContent),
    ["Guides", "ArchiMate reference", "Project"],
  );
  assert.ok(library.querySelector("#relationships").open);
  const kinds = JSON.parse(readFileSync("../contract/kinds.json", "utf8"));
  for (const [name, kind] of Object.entries(kinds)) {
    if (kind.category === "resource") continue;
    const topic =
      kind.category === "relationship"
        ? "relationships"
        : kind.category === "connector"
          ? "junctions"
          : kind.group.replaceAll("_", "-");
    const doc = library.querySelector(
      `.catalog a[href="docs/kinds/${name}/README.html"]`,
    );
    assert.equal(doc.closest("details").id, topic, name);
    const file = output + "documentation/" + doc.getAttribute("href");
    assert.ok(readFileSync(file, "utf8").includes("index.html#" + topic));
  }
  const input = library.querySelector("input");
  function search(query) {
    input.value = query;
    input.dispatchEvent(new window.Event("input"));
  }
  const open = () =>
    [...library.querySelectorAll("details[open]")].map((t) => t.id);
  library.querySelector("#business").open = true;
  const before = open();
  search("relationships serving");
  assert.deepEqual(open(), ["relationships"]);
  assert.equal(
    library.querySelector("#relationships summary small").textContent,
    "1",
  );
  assert.equal(library.querySelectorAll("section:not([hidden])").length, 1);
  search("Modeling in YAML");
  assert.deepEqual(open(), ["modeling-in-yaml"]);
  search("no-such-category");
  assert.deepEqual(open(), []);
  assert.match(
    library.querySelector('[role="status"]').textContent,
    /No results/,
  );
  search("");
  assert.deepEqual(open(), before);
  assert.equal(library.querySelectorAll("details[hidden]").length, 0);
});
