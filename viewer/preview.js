// Run from viewer/ with the Python CLI installed. No server is required.
import { execFileSync } from "node:child_process";
import { writeFileSync } from "node:fs";
import { JSDOM } from "jsdom";
import { select } from "d3-selection";
import { render } from "./web/diagram.js";

const data = JSON.parse(
  execFileSync("archyaml", [
    "export",
    "../examples/intelligence.yaml",
    "--strict",
  ]),
);
const { document } = new JSDOM('<svg xmlns="http://www.w3.org/2000/svg"></svg>')
  .window;
const svg = select(document.querySelector("svg"));
const {
  box: [x, y, w, h],
} = render(
  svg,
  data,
  data.views.find((v) => v.id === "overview"),
);
svg.attr("viewBox", [x - 25, y - 25, w + 50, h + 50].join(" "));
writeFileSync("../docs/intelligence.svg", svg.node().outerHTML + "\n");
