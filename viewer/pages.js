// Bundle only the public exercise. Never copy a mounted API workspace.
import { execFileSync } from "node:child_process";
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";

const project = "intelligence.yaml";
const model = execFileSync("archyaml", [
  "export",
  "../examples/" + project,
  "--strict",
  "--with-context",
]);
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
const html = readFileSync("dist/index.html", "utf8")
  .replaceAll('"/assets/', '"./assets/')
  .replace("<body>", `<body data-example="${project}">`);
writeFileSync(out + "/index.html", html);
writeFileSync(out + "/model.json", model);
writeFileSync(out + "/.nojekyll", "");
