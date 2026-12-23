// Publish a single, explicitly selected project.
import { execFileSync } from "node:child_process";
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";

import { basename, resolve } from "node:path";
import { JSDOM } from "jsdom";

const [, , input, source] = process.argv;
if (!input)
  throw Error("Supply a project YAML path and optionally an HTTPS source URL.");
const project = resolve(input);
const model = execFileSync(
  "archiyaml",
  ["export", project, "--strict", "--with-context"],
  { maxBuffer: 32 * 1024 * 1024 },
);
const out = "dist/pages";
mkdirSync(out + "/assets", { recursive: true });
for (const file of [
  "app.js",
  "app.css",
  "inter-latin-wght-normal.woff2",
  "Inter-LICENSE.txt",
]) {
  copyFileSync("dist/" + file, out + "/assets/" + file);
}
const page = new JSDOM(readFileSync("dist/index.html", "utf8"));
const { document } = page.window;
document.querySelector("script").src = "./assets/app.js";
document.querySelector("link").href = "./assets/app.css";
document.body.dataset.project = basename(project);
if (source) {
  const url = new URL(source);
  if (url.protocol !== "https:" || url.username || url.password)
    throw Error("Supply a public HTTPS source URL.");
  document.body.dataset.source = url.href;
}
writeFileSync(out + "/index.html", page.serialize());
writeFileSync(out + "/model.json", model);
writeFileSync(out + "/.nojekyll", "");
