// Run from src/frontend/ with the Python CLI installed. No server is required.
import { execFileSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { JSDOM } from "jsdom";
import { select } from "d3-selection";
import { render } from "./web/diagram.js";

const [, , input, viewId, output] = process.argv;
if (!input || !viewId || !output)
  throw Error("Supply a project YAML path, view ID and SVG output path.");
const data = JSON.parse(
  execFileSync("archiyaml", ["export", input, "--strict"]),
);
const view = data.views.find((v) => v.id === viewId);
if (!view) throw Error("Unknown view " + viewId);
const { document } = new JSDOM('<svg xmlns="http://www.w3.org/2000/svg"></svg>')
  .window;
const svg = select(document.querySelector("svg"));
const {
  box: [x, y, w, h],
} = render(svg, data, view);
svg.attr("viewBox", [x - 25, y - 25, w + 50, h + 50].join(" "));
writeFileSync(output, svg.node().outerHTML + "\n");
