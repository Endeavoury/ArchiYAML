// Publish a single, explicitly selected project.
import { execFileSync } from "node:child_process";
import { cpSync, rmSync, readFileSync, writeFileSync } from "node:fs";

import { basename, resolve } from "node:path";
import { JSDOM } from "jsdom";

const [, , input, source] = process.argv;
if (!input)
  throw Error("Supply a project YAML path and optionally an HTTPS source URL.");
const project = resolve(input);
const model = execFileSync(
  "archyaml",
  ["export", project, "--strict", "--with-context"],
  { maxBuffer: 32 * 1024 * 1024 },
);
const out = "dist/pages";
rmSync(out, { recursive: true, force: true });
cpSync("dist/build/browser", out, { recursive: true });
cpSync("../../LICENSE", out + "/LICENSE");
const page = new JSDOM(readFileSync(out + "/index.html", "utf8"));
const { document } = page.window;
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
