// The default build includes the product site. Explicit manifests stay standalone.
import { execFileSync } from "node:child_process";
import {
  cpSync,
  mkdirSync,
  rmSync,
  readFileSync,
  writeFileSync,
} from "node:fs";
import { basename, resolve } from "node:path";
import { deepStrictEqual } from "node:assert";
import { JSDOM } from "jsdom";
import { metadata, sitemap } from "./site/seo.js";
import { buildSite } from "./site/build.js";

const [, , input, source] = process.argv;
const out = "dist/pages";
rmSync(out, { recursive: true, force: true });

// A standalone CLI preview keeps its bundle next to its model.
const standalone = input && input !== "--examples";
const bundle = standalone ? out : out + "/assets";
cpSync("dist/build/browser", bundle, { recursive: true });
cpSync("../../LICENSE.md", bundle + "/LICENSE");
writeFileSync(out + "/.nojekyll", "");
const viewer = readFileSync(bundle + "/index.html", "utf8");
if (!standalone) rmSync(bundle + "/index.html");

function publish(project, directory, yamlUrl, examples) {
  const model = execFileSync(
    "archiyaml",
    ["export", project, "--strict", "--with-context"],
    { maxBuffer: 32 * 1024 * 1024 },
  );
  const page = new JSDOM(viewer);
  const { document } = page.window;
  document.body.dataset.project = basename(project);
  if (examples) {
    mkdirSync(directory);
    cpSync(bundle + "/brand.svg", directory + "/brand.svg");
    document.body.dataset.examples = JSON.stringify(examples);
    for (const script of document.querySelectorAll("script[src]"))
      script.src = "../assets/" + script.getAttribute("src");
    for (const sheet of document.querySelectorAll('link[rel="stylesheet"]'))
      sheet.href = "../assets/" + sheet.getAttribute("href");
  }
  if (yamlUrl) {
    const url = new URL(yamlUrl);
    if (url.protocol !== "https:" || url.username || url.password)
      throw Error("Supply a public HTTPS source URL.");
    document.body.dataset.source = url.href;
  }
  const data = JSON.parse(model).data;
  if (examples) {
    const id = data.model.id;
    const projectName = examples.find((e) => e.file === id + ".yaml").name;
    const content = document.querySelector("archy-viewer");
    function render(path, title, description) {
      const file = path + "index.html";
      mkdirSync(directory + path, { recursive: true });
      content.replaceChildren();
      const heading = document.createElement("h1");
      heading.textContent = title;
      const intro = document.createElement("p");
      intro.textContent = description;
      content.append(heading, intro);
      if (!path) {
        const list = document.createElement("ul");
        for (const view of data.views) {
          const link = document.createElement("a");
          link.href = "view/" + view.id + "/";
          link.textContent = view.name;
          const item = document.createElement("li");
          item.append(link);
          list.append(item);
        }
        content.append(list);
      }
      const html = page
        .serialize()
        .replace(/<title>.*?<\/title>/, () =>
          metadata(
            id + "/" + file,
            title + " · ArchiYAML",
            path ? title + ". " + description : description,
          ),
        );
      writeFileSync(directory + file, html);
    }
    render(
      "",
      projectName + " demo",
      "Explore " +
        data.views.length +
        " interactive views in the " +
        projectName +
        " example model. Select a diagram to inspect elements and relationships.",
    );
    for (const node of document.querySelectorAll(
      "head link[href], script[src]",
    )) {
      const key = node.hasAttribute("href") ? "href" : "src";
      node.setAttribute(key, "../../" + node.getAttribute(key));
    }
    for (const view of data.views) {
      if (!/^[a-z0-9-]+$/.test(view.id)) throw Error("Invalid demo view ID");
      render(
        "view/" + view.id + "/",
        view.name + " · " + projectName,
        view.description ||
          "Inspect " + view.name + " in the " + projectName + " model.",
      );
    }
  } else writeFileSync(directory + "/index.html", page.serialize());
  writeFileSync(directory + "/model.json", model);

  return data;
}

if (standalone) {
  publish(resolve(input), out, source);
} else {
  buildSite(out);
  const examples = [
    { id: "google", name: "Google", path: "google/" },
    { id: "intelligence", name: "US Intelligence", path: "intelligence/" },
  ];
  for (const { id, path } of examples) {
    const root = resolve("../../example", id);
    const projects = examples.map((entry) => ({
      name: entry.name,
      file: entry.id + ".yaml",
      href: "../" + entry.path,
    }));
    const data = publish(
      root + "/" + id + ".yaml",
      out + "/" + path,
      source && source + "/" + id,
      projects,
    );
    deepStrictEqual(
      data,
      JSON.parse(readFileSync(root + "/exports/" + id + ".json", "utf8")),
    );
  }
  cpSync("../../version.txt", out + "/version.txt");
  sitemap(out);
}
