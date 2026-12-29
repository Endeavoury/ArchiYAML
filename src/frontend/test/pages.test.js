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
  ["releases/"],
  ["how-it-works/"],
  ["documentation/"],
  ["cli/"],
]) {
  test(`Pages serves ${path} directly`, () => {
    const root = "https://example.org/ArchiYAML/";
    const target = root + path;
    const directory = "../../" + path;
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
      [root + "google/", root + "intelligence/"],
    );
    assert.equal(viewer.querySelector("script").src, "../assets/main.js");
    assert.equal(
      viewer.querySelector('link[rel="stylesheet"]').href,
      "../assets/styles.css",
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

test("legacy bookmarks move to direct paths without leaking parameters or redirecting unrelated URLs", () => {
  const script = new JSDOM(
    readFileSync("../../404.html", "utf8"),
  ).window.document.querySelector("script").textContent;
  for (const [path, expected] of [
    ["/gh-pages/features/", "/features/"],
    [
      "/gh-pages/documentation/docs/cli.html#usage",
      "/documentation/docs/cli.html#usage",
    ],
    [
      "/ArchiYAML/gh-pages/google/?lang=en#view/overview",
      "/ArchiYAML/google/#view/overview",
    ],
    ["/gh-pages//example.net", "/example.net"],
    ["/missing/"],
    ["/other/gh-pages/docs/"],
  ]) {
    const origin = "https://example.org";
    let destination;
    runInNewContext(script, {
      URL,
      location: {
        href: origin + path,
        replace: (value) => (destination = value),
      },
    });
    assert.equal(destination, expected && origin + expected);
  }
});

test("the product homepage opens two live examples", () => {
  const folder = "../../";
  const { document, destination } = home("#examples", folder);
  assert.equal(destination, undefined);
  assert.match(document.title, /ArchiYAML/);
  assert.deepEqual(
    [...document.querySelectorAll("#examples a")].map((a) =>
      a.getAttribute("href"),
    ),
    ["google/view/overview/", "intelligence/view/overview/"],
  );
  for (const link of document.querySelectorAll('a[href^="#"]'))
    assert.ok(document.getElementById(link.hash.slice(1)), link.href);
  for (const asset of document.querySelectorAll("img,script[src],link,use")) {
    const file = (
      asset.getAttribute("src") || asset.getAttribute("href")
    ).split("#")[0];
    if (file.startsWith("https://")) continue;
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
  assert.equal(getComputedStyle(document.querySelector("nav")).display, "flex");
  button.click();
  assert.equal(button.getAttribute("aria-expanded"), "true");
  const demos = document.querySelector('nav a[href="demos/"]');
  demos.addEventListener("click", (event) => event.preventDefault());
  demos.click();
  assert.equal(button.getAttribute("aria-expanded"), "false");
});

test("old Google bookmarks preserve the diagram selection and drop the query", () => {
  for (const hash of [
    "#view/retry",
    "#overview",
    "#element/worker?view=retry",
    "#relationship/send?view=retry",
  ]) {
    assert.equal(
      home(hash).destination,
      "https://example.org/ArchiYAML/google/" + hash,
    );
  }
  for (const hash of ["", "#business", "#migration", "#examples"])
    assert.equal(home(hash).destination, undefined);
  assert.match(home("#features").destination, /features\/$/);
  assert.match(home("#start").destination, /getting-started.html$/);
});

const output = "../../";
function common(window, folder = output) {
  runInNewContext(readFileSync(folder + "site/common.js", "utf8"), {
    window,
    document: window.document,
    location: window.location,
    navigator: window.navigator,
    setTimeout: () => {},
  });
}

test("Demos expands the two homepage projects with live view links", () => {
  const { document } = home();
  const demos = page("demos").document;
  assert.equal(demos.querySelectorAll("main > *").length, 1);
  assert.equal(demos.querySelector("main .story"), null);
  assert.equal(demos.querySelectorAll(".projects article").length, 2);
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
      text: article.querySelector("p").textContent.trim().replace(/\s+/g, " "),
      target: article.querySelector("a").href,
      image: article.querySelector("img").src,
    }));
  assert.deepEqual(projects(demos), projects(document));
  for (const card of demos.querySelectorAll(".projects article")) {
    const id = card.querySelector(".button").pathname.split("/").at(-4);
    const model = JSON.parse(
      readFileSync(output + id + "/model.json", "utf8"),
    ).data;
    assert.deepEqual(
      [...card.querySelectorAll(".metrics strong")].map((node) =>
        Number(node.textContent),
      ),
      [model.elements.length, model.relationships.length, model.views.length],
    );
    const links = [...card.querySelectorAll(".view-links a")];
    assert.equal(links.length, 3);
    for (const link of links) {
      assert.equal(link.search + link.hash, "");
      assert.ok(
        model.views.some(
          (view) =>
            link.pathname.endsWith("/" + id + "/view/" + view.id + "/") &&
            link.querySelector("small").textContent === view.name,
        ),
      );
    }
  }
});

test("Features covers seven layers and the full type catalog, with CLI examples outside the header", () => {
  const features = page("features").document;
  for (const doc of [
    home().document,
    features,
    page("demos").document,
    page("documentation").document,
    page("cli").document,
  ])
    assert.equal(doc.querySelector('header a[href$="cli/"]'), null);
  const links = [...features.querySelectorAll(".coverage ol a")];
  const walkthrough = page("how-it-works").document;
  assert.deepEqual(
    links.map((a) => a.hash),
    [...walkthrough.querySelectorAll(".layers a")].map((a) => a.hash),
  );
  assert.equal(links.length, 7);
  assert.equal(features.querySelector(".facts strong").textContent, "7");
  assert.match(
    features.querySelector(".facts").textContent,
    /All types available/,
  );
  const types = Object.values(
    JSON.parse(readFileSync("../contract/kinds.json", "utf8")),
  ).filter((kind) => kind.category !== "resource");
  assert.equal(
    Number(features.querySelector(".facts li:nth-child(2) strong").textContent),
    types.length,
  );
  assert.match(
    readFileSync(output + "documentation/docs/cli.html", "utf8"),
    /https:\/\/archiyaml.com\/cli\//,
  );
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

test("the viewer keeps the full sidebar while switching between related and distant documents", async () => {
  const window = page("documentation");
  const { document } = window;
  const root = window.location.href;
  window.scrollTo = () => {};
  const requests = [];
  window.fetch = async (url) => {
    requests.push(url.href);
    const path = url.pathname.split("/documentation/")[1] || "index.html";
    return {
      ok: true,
      text: async () => readFileSync(output + "documentation/" + path, "utf8"),
    };
  };
  common(window);
  const tree = document.querySelector(".shelves");
  const active = () => tree.querySelector('[aria-current="page"]');
  assert.equal(active().href, root + "index.html");
  const open = async (file) => {
    tree.querySelector(`a[href="${root + file}"]`).click();
    await new Promise((resolve) => setImmediate(resolve));
    assert.equal(window.location.href, root + file);
    assert.equal(active().href, root + file);
    assert.equal(document.querySelector(".shelves"), tree);
    assert.equal(
      document.querySelector("nav a").href,
      new URL("../features/", root).href,
    );
    assert.ok(active().closest("details").open);
    assert.ok(document.querySelector(".markdown h1"));
  };
  await open("docs/kinds/Serving/README.html");
  assert.equal(active().closest("details").dataset.topic, "relationships");
  assert.ok(
    active().closest("details").querySelector('a[href$="Flow/README.html"]'),
  );
  assert.equal(
    document.querySelector(".parents a:last-child").href,
    root + "docs/kinds/README.html",
  );
  assert.match(document.querySelector(".source").href, /Serving\/README.md$/);
  assert.equal(
    document.querySelector(".outline a").href,
    window.location.href + "#when-to-use-it",
  );
  await open("docs/kinds/Flow/README.html");
  await open("LICENSE.html");
  assert.equal(requests.length, 3);
  assert.equal(document.querySelectorAll(".catalog [aria-current]").length, 1);
  const back = new Promise((resolve) =>
    window.addEventListener("popstate", resolve, { once: true }),
  );
  window.history.back();
  await back;
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal(active().href, root + "docs/kinds/Flow/README.html");
  assert.equal(document.querySelector(".markdown h1").textContent, "Flow");
});

test("mobile documentation keeps the parent and siblings accessible without fetching", () => {
  const window = new JSDOM(
    readFileSync(output + "documentation/docs/kinds/Node/README.html", "utf8"),
  ).window;
  window.matchMedia = () => ({ matches: true, addEventListener() {} });
  common(window);
  const browse = window.document.querySelector(".browse");
  assert.equal(browse.open, false);
  browse.querySelector("summary").click();
  assert.ok(browse.open);
  const topic = browse
    .querySelector(".catalog [aria-current]")
    .closest("details");
  assert.equal(topic.dataset.topic, "technology");
  assert.ok(topic.open);
  assert.ok(topic.querySelector('a[href$="Device/README.html"]'));
  assert.ok(browse.querySelector('.parents a[href$="kinds/README.html"]'));
  browse.dispatchEvent(new window.KeyboardEvent("keydown", { key: "Escape" }));
  assert.equal(browse.open, false);
});

test("a slow document cannot overwrite a more recent selection", async () => {
  const window = page("documentation");
  const { document } = window;
  window.scrollTo = () => {};
  let finish;
  const slow = new Promise((resolve) => {
    finish = resolve;
  });
  window.fetch = async (url) => ({
    ok: true,
    text: async () => {
      if (url.pathname.endsWith("/FAQ.html")) await slow;
      return readFileSync(
        output + "documentation/" + url.pathname.split("/documentation/")[1],
        "utf8",
      );
    },
  });
  common(window);
  const tree = document.querySelector(".shelves");
  tree.querySelector('[href$="/FAQ.html"]').click();
  tree.querySelector('[href$="/docs/viewer.html"]').click();
  await new Promise((resolve) => setImmediate(resolve));
  finish();
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal(
    document.querySelector(".filepath").textContent,
    "docs/viewer.md",
  );
  assert.match(window.location.href, /docs\/viewer.html$/);
  document.querySelector(".parents a").click();
  await new Promise((resolve) => setImmediate(resolve));
  assert.equal(
    document.querySelector(".filepath").textContent,
    "docs/README.md",
  );
  assert.equal(document.querySelector(".shelves"), tree);
});

test("every page in the sitemap has a clean, self-canonical URL and metadata", () => {
  const root = "https://archiyaml.com/";
  assert.ok(
    readFileSync(output + "robots.txt", "utf8").includes(
      "Sitemap: " + root + "sitemap.xml",
    ),
  );
  const xml = readFileSync(output + "sitemap.xml", "utf8");
  const entries = [...xml.matchAll(/<loc>(.*?)<\/loc>/g)].map(
    (match) => match[1],
  );
  const urls = new Set(entries);
  assert.equal(entries.length, urls.size);
  for (const url of urls) {
    assert.ok(url.startsWith(root));
    assert.doesNotMatch(url, /gh-pages|[?#]|index\.html/);
    const html = readFileSync(
      output + url.slice(root.length) + (url.endsWith("/") ? "index.html" : ""),
      "utf8",
    );
    assert.ok(html.includes('rel="canonical" href="' + url + '"'), url);
    assert.match(html, /name="description" content="[^"]+"/);
    assert.ok(html.includes('property="og:url" content="' + url + '"'));
    assert.doesNotMatch(html, /href="(?:\.\.\/)*gh-pages\//);
  }
  for (const project of ["google", "intelligence"]) {
    const { data } = JSON.parse(
      readFileSync(output + project + "/model.json", "utf8"),
    );
    for (const view of data.views)
      assert.ok(urls.has(root + project + "/view/" + view.id + "/"));
  }
});

test("the header and footer open the release archive from every site section", () => {
  for (const doc of [
    home().document,
    ...[
      "cli",
      "how-it-works",
      "features",
      "documentation",
      "demos",
      "releases",
      "releases/2.7.1",
    ].map((name) => page(name).document),
  ]) {
    for (const area of ["header", "footer"]) {
      const link = doc.querySelector(area + ' a[href$="releases/"]');
      assert.equal(link.textContent, "Releases");
      assert.equal(link.href, "https://example.org/ArchiYAML/releases/");
    }
  }
});

test("release pages expose the published assets for each version, including reissues", () => {
  const catalog = JSON.parse(
    readFileSync(output + "releases/catalog.json", "utf8"),
  );
  const doc = page("releases").document;
  const rows = [...doc.querySelectorAll(".release-row")];
  const versions = rows.map((row) => row.getAttribute("href").slice(0, -1));
  assert.equal(versions.length, new Set(versions).size);
  assert.ok(versions.includes("2.6.3"));
  assert.equal(doc.querySelector("nav [aria-current]").textContent, "Releases");
  const latest = readFileSync(output + "version.txt", "utf8").trim();
  assert.equal(
    doc.querySelector(".release-hero .button").href,
    doc.URL + latest.slice(1) + "/",
  );
  for (const [tag, release] of Object.entries(catalog)) {
    const version = tag.split("v").at(-1);
    assert.ok(versions.includes(version));
    const details = page("releases/" + version).document;
    assert.equal(
      details.querySelector("h1").textContent,
      "ArchiYAML " + version,
    );
    assert.ok(details.querySelector("main .markdown").textContent.trim());
    assert.equal(
      details.querySelector("nav [aria-current]").textContent,
      "Releases",
    );
    const files = [
      ...details.querySelectorAll(
        '#downloads a.release-file[href*="/download/"]',
      ),
    ];
    assert.deepEqual(
      files.map((a) => a.href),
      Object.keys(release.files).map(
        (name) =>
          "https://github.com/Endeavoury/ArchiYAML/releases/download/" +
          tag +
          "/" +
          encodeURIComponent(name),
      ),
    );
    assert.ok(details.querySelector('a[href$="/' + tag + '.zip"]'));
  }
  const source = page("releases/2.6.3").document;
  assert.equal(source.querySelector('a[href*="/releases/download/"]'), null);
  assert.match(
    source.querySelector("#downloads").textContent,
    /no published packages/,
  );
});

test("release filtering searches full notes and restores the list when cleared", () => {
  const window = page("releases");
  const doc = window.document;
  const input = doc.querySelector(".release-history input");
  assert.ok(input.parentElement.hidden);
  common(window);
  assert.equal(input.parentElement.hidden, false);
  const search = (term) => {
    input.value = term;
    input.dispatchEvent(new window.Event("input"));
    return [...doc.querySelectorAll(".release-row:not([hidden]) strong")].map(
      (s) => s.textContent,
    );
  };
  assert.deepEqual(search("2.6.3"), ["v2.6.3"]);
  assert.ok(search("CodeQL findings").includes("v2.7.0"));
  assert.deepEqual(search("not a real release"), []);
  assert.match(doc.querySelector('[role="status"]').textContent, /No matching/);
  assert.equal(search("").length, doc.querySelectorAll(".release-row").length);
});
