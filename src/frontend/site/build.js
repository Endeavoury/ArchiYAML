import { metadata } from "./seo.js";
import { execFileSync } from "node:child_process";
import { cpSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { JSDOM } from "jsdom";
import { parse, stringify } from "yaml";
import { releases } from "./releases.js";
import { documentation } from "./documentation.js";

const read = (file) => readFileSync(file, "utf8");
const escape = (text) =>
  text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const repo = "https://github.com/Endeavoury/ArchiYAML/blob/master/";
const guide = "docs/demo/delivery";
const manifest = guide + "/architecture.yaml";

function codeBlock(label, code, yaml = false) {
  const text = escape(code.trimEnd());
  const content = yaml
    ? text.replace(/^(\s*(?:- )?)([\w]+:)(.*)$/gm, "$1<b>$2</b><span>$3</span>")
    : text;
  return `<div class="terminal">
    <div class="caption">${label}
      <button class="copy" hidden><span aria-live="polite">Copy</span></button>
    </div>
    <pre><code>${content}</code></pre>
  </div>`;
}

function cliExamples() {
  const examples = [
    [
      "Start a project",
      "Run these commands in a new, empty directory. The microservices template creates a manifest and an elements folder. Strict validation checks references and relationship rules.",
      "archiyaml init --template microservices\narchiyaml validate --strict",
    ],
    [
      "Draft a model in chat",
      'Choose a provider and model, then ask for an order tracking service that supports order fulfillment. Type <code>/show</code> to inspect the YAML. In 2.7.1, use <code>/model</code> to switch models or <a href="../documentation/docs/chat.html">follow the chat guide</a> to change the default.',
      "archiyaml chat",
    ],
    [
      "Inspect a view",
      "From the ArchiYAML repository root, resolve the application view. Look for the two nodes and the Serving relationship from tracking to fulfillment.",
      `archiyaml view ${manifest} application --json`,
    ],
    [
      "Trace the impact of an outage",
      "Start at the tracking runtime and follow the path to the delivery goal. The result lists each relationship and the view in which you can inspect it.",
      `archiyaml impact ${manifest} runtime --target reliable`,
    ],
    [
      "Generate a diagram",
      "Export the application viewpoint as Mermaid. Paste the output into a Mermaid code block in a pull request to show the service dependency.",
      `archiyaml diagram --file ${manifest} --viewpoint application`,
    ],
    [
      "Review model quality",
      "Check documentation, ownership, naming, connections and validation. This small example leaves ownership and documentation open for you to fill in.",
      `archiyaml score --file ${manifest}`,
    ],
    [
      "Preview a repository scan",
      "Run this in your own source directory to inspect inferred components, APIs and data objects. The dry run writes the result to your terminal.",
      "archiyaml scan . --dry-run",
    ],
  ];
  return `<section class="wrap block">
    <p class="eyebrow">CLI examples</p><h1>Model from your terminal.</h1>
    <p class="intro-text">After you <a href="../documentation/docs/installation.html">install the CLI</a>, try these commands. The view, impact, diagram and quality examples use the <a href="../how-it-works/">order tracking model</a> in a local checkout.</p>
    <div class="commands">${examples
      .map(
        ([title, body, command], i) => `<article>
      <div><p class="eyebrow">0${i + 1}</p><h2>${title}</h2><p>${body}</p></div>
      ${codeBlock("Terminal", command)}
    </article>`,
      )
      .join("")}</div>
    <a class="button" href="../documentation/docs/commands.html">Full command reference →</a>
  </section>`;
}

function walkthrough() {
  const { spec } = parse(read("../../" + manifest));
  const layers = spec.views.filter((v) => v.spec.edges.length === 1);
  const links = layers.map(
    ({ metadata }) =>
      `<a href="#${metadata.name}">${escape(metadata.title)}</a>`,
  );
  const descriptions = {
    prompts:
      "Late deliveries create pressure for change. Influence points from the driver to the goal it affects.",
    achieves:
      "A capability contributes to an outcome. Delivery management helps the team meet its goal of reliable deliveries.",
    produces:
      "A work package is the effort. The tracking release is the deliverable that the pilot produces.",
    implements:
      "Fulfilling an order puts the delivery management capability into practice. The capability also appears in Strategy.",
    supports:
      "Order tracking provides status information to the fulfillment process. Serving points from the service to its consumer.",
    hosts:
      "The tracking runtime makes the application service available. The same service appears in Application.",
    contains:
      "The distribution center includes the runtime. Aggregation groups the two while keeping their identities separate.",
  };
  function element(id) {
    const file = guide + "/elements/" + id + ".yaml";
    const text = read("../../" + file);
    const { metadata, kind, spec } = parse(text);
    return {
      node: `<div class="node ${spec.group}"><small>${escape(kind)}</small><strong>${escape(metadata.title)}</strong></div>`,
      code: codeBlock(`<a href="${repo + file}">${id}.yaml ↗</a>`, text, true),
    };
  }
  const views = layers.map((view) => {
    const ref = view.spec.edges[0].ref;
    const edge = spec.relationships.find((r) => r.metadata.name === ref);
    const source = element(edge.spec.source);
    const target = element(edge.spec.target);
    return `<section class="example-view" id="${view.metadata.name}">
      <h2>${escape(view.metadata.title)}</h2><p>${descriptions[ref]}</p>
      <div class="diagram">${source.node}<a class="connector" href="../documentation/docs/kinds/${edge.kind}/README.html">${edge.kind}</a>${target.node}</div>
      <div class="snippets">
        <div><h3>Source element</h3>${source.code}</div>
        <div><h3>Relationship</h3>${codeBlock(`<a href="${repo + manifest}">spec.relationships ↗</a>`, stringify([edge]), true)}</div>
        <div><h3>Target element</h3>${target.code}</div>
      </div>
      <details><summary>View definition in architecture.yaml</summary>${codeBlock("spec.views", stringify([view]), true)}</details>
    </section>`;
  });
  return `<section class="wrap block walkthrough">
    <p class="eyebrow">How it works</p><h1>From YAML to diagram.</h1>
    <p class="intro-text">Each element has its own file. A relationship in <a href="${repo + manifest}">architecture.yaml</a> connects two elements by ID. Choose a layer to compare the diagram with the exact records it uses.</p>
    <div class="layers" aria-label="Choose a layer" role="group">${links.join("")}</div>
    ${views.join("")}
    <p>Run the same model locally with the <a href="../cli/">CLI examples →</a></p>
  </section>`;
}

function demos(home) {
  const section = JSDOM.fragment(home).querySelector("#examples");
  for (const link of section.querySelectorAll("[href], [src]")) {
    const attr = link.hasAttribute("href") ? "href" : "src";
    link.setAttribute(attr, "../" + link.getAttribute(attr));
  }
  for (const heading of section.querySelectorAll("h2, h3")) {
    const title = section.ownerDocument.createElement(
      heading.localName === "h2" ? "h1" : "h2",
    );
    title.textContent = heading.textContent;
    heading.replaceWith(title);
  }
  section
    .querySelector("h1")
    .insertAdjacentHTML(
      "afterend",
      '<p class="intro-text">Open a model in your browser or jump straight to a question. Select an element to inspect its connections, then follow it into another view. Both scenarios are fictional and use public sources.</p>',
    );
  const questions = {
    google: [
      ["search-lag", "Why does Search still show the old venue?"],
      ["retry", "How can the bookshop avoid duplicate notices?"],
      ["outcomes", "Why do 48 bookings produce only 35 measured events?"],
    ],
    intelligence: [
      ["intelligence-tools", "How do analysts map access to a berth?"],
      [
        "evidence-check",
        "Can the ship enter the channel but still fail to unload?",
      ],
      ["follow-up", "Where do unanswered questions go after the briefing?"],
    ],
  };
  for (const card of section.querySelectorAll(".projects article")) {
    const launch = card.querySelector("a");
    const id = launch.getAttribute("href").split("/")[1];
    const model = JSON.parse(read(`../../example/${id}/exports/${id}.json`));
    const metrics = ["elements", "relationships", "views"].map(
      (key) => `<li><strong>${model[key].length}</strong> ${key}</li>`,
    );
    const links = questions[id].map(([viewId, question]) => {
      const view = model.views.find((v) => v.id === viewId);
      if (!view) throw Error(`Missing demo view ${id}/${viewId}`);
      return `<li><a href="../${id}/view/${view.id}/"><span><small>${escape(view.name)}</small>${escape(question)}</span><svg aria-hidden="true"><use href="../site/icons.svg#arrow"/></svg></a></li>`;
    });
    launch.className = "button";
    launch.insertAdjacentHTML(
      "beforebegin",
      `<ul class="metrics">${metrics.join("")}</ul>`,
    );
    card.insertAdjacentHTML(
      "beforeend",
      `<section class="view-links"><h3>Explore by question</h3><ul>${links.join("")}</ul></section>`,
    );
  }
  return section.outerHTML;
}

export function buildSite(out) {
  cpSync("../../site", out + "/site", { recursive: true });
  cpSync("../../404.html", out + "/404.html");
  const home = read("../../index.html");
  writeFileSync(out + "/index.html", home);
  const [before, rest] = home.split('<main id="main">');
  const after = rest.slice(rest.indexOf("</main>"));
  cpSync("../../robots.txt", out + "/robots.txt");
  const summaries = {
    features:
      "Explore all 73 ArchiMate types, model validation, Git workflows, interactive views and integrations in ArchiYAML.",
    cli: "Try ArchiYAML CLI commands to create a model, validate YAML, inspect connections and export architecture diagrams.",
    demos:
      "Explore the Google and US Intelligence example models. Follow a bookstore venue change or a port reopening decision across architecture views.",
    "how-it-works":
      "See how YAML elements and relationships become an ArchiMate diagram. Inspect the source and target of each connection.",
  };
  function page(file, title, body, summary) {
    const up = "../".repeat(file.split("/").length - 1);
    const section = file.split("/")[0];
    function shell(html) {
      return html
        .replace(/(src|href)="(?!https?:|#main)([^"]+)"/g, `$1="${up}$2"`)
        .replace('url("assets/media/', `url("${up}assets/media/`)
        .replace(/<title>[\s\S]*?<\/script>/, () =>
          metadata(
            file,
            title +
              (section === "documentation" && title !== "Documentation"
                ? " · ArchiYAML documentation"
                : " · ArchiYAML"),
            summary || summaries[section],
          ),
        )
        .replace(/ *<script defer src="[^"]*site\/home.js"><\/script>\n/, "")
        .replaceAll(up + "./", up);
    }
    const target = out + "/" + file;
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(
      target,
      shell(before).replace(
        `href="${up}${section}/"`,
        `aria-current="${file === section + "/index.html" ? "page" : "location"}" href="${up}${section}/"`,
      ) +
        '<main id="main" class="inside">' +
        body +
        shell(after),
    );
  }
  const start = read("site/start.html");
  page(
    "features/index.html",
    "Features",
    (read("site/features.html") + start).replaceAll(
      'href="site/',
      'href="../site/',
    ),
  );
  page("cli/index.html", "CLI examples", cliExamples());
  page("demos/index.html", "Demos", demos(home));
  execFileSync("archiyaml", ["validate", "../../" + manifest, "--strict"]);
  page("how-it-works/index.html", "How it works", walkthrough());
  documentation(out, page);
  releases(out, page);
}
