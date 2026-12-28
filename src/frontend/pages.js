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

const [, , input, source] = process.argv;
const out = "dist/pages";
rmSync(out, { recursive: true, force: true });

// Keep the viewer bundle at the root for both examples and the CLI preview.
cpSync("dist/build/browser", out, { recursive: true });
cpSync("../../LICENSE.md", out + "/LICENSE");
writeFileSync(out + "/.nojekyll", "");
const viewer = readFileSync(out + "/index.html", "utf8");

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
    cpSync(out + "/brand.svg", directory + "/brand.svg");
    document.body.dataset.examples = JSON.stringify(examples);
    for (const script of document.querySelectorAll("script[src]"))
      script.src = "../" + script.getAttribute("src");
    for (const sheet of document.querySelectorAll('link[rel="stylesheet"]'))
      sheet.href = "../" + sheet.getAttribute("href");
  }
  if (yamlUrl) {
    const url = new URL(yamlUrl);
    if (url.protocol !== "https:" || url.username || url.password)
      throw Error("Supply a public HTTPS source URL.");
    document.body.dataset.source = url.href;
  }
  writeFileSync(directory + "/index.html", page.serialize());
  writeFileSync(directory + "/model.json", model);

  return JSON.parse(model).data;
}

if (input && input !== "--examples") {
  publish(resolve(input), out, source);
} else {
  cpSync("../../site", out + "/site", { recursive: true });
  const home = readFileSync("../../index.html", "utf8");
  writeFileSync(out + "/index.html", home.replaceAll("gh-pages/", ""));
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
}
