import { execFileSync } from "node:child_process";
import {
  cpSync,
  mkdirSync,
  readFileSync,
  statSync,
  writeFileSync,
} from "node:fs";
import { posix as path } from "node:path";
import MarkdownIt from "markdown-it";
import GithubSlugger from "github-slugger";
import { renderMermaidSVG } from "beautiful-mermaid";

const github = "https://github.com/Endeavoury/ArchiYAML";
const md = new MarkdownIt({ html: false });
const escape = md.utils.escapeHtml;
const route = (file) =>
  file.replace(/^\.github\//, "github/").replace(/\.md$/i, ".html");
const source = (file) => github + "/blob/master/" + file;

function category(file) {
  if (file.startsWith("docs/kinds/")) return "ArchiMate reference";
  if (file.startsWith("docs/")) return "Guides";
  if (file.startsWith("example/")) return "Examples";
  if (file.startsWith(".github/") || file.startsWith("src/"))
    return "Templates and skills";
  return "Project";
}

function linkTo(href, file, files) {
  if (/^(?:[a-z]+:|[/#])/i.test(href)) return href;
  const [ref, suffix = ""] = href.split(/([?#].*)/);
  const target = path.join(path.dirname(file), decodeURIComponent(ref));
  if (files.has(target) && /\.md$/i.test(target))
    return path.relative(path.dirname(route(file)), route(target)) + suffix;
  const directory = statSync("../../" + target, {
    throwIfNoEntry: false,
  })?.isDirectory();
  return `${github}/${directory ? "tree" : "blob"}/master/${encodeURI(target)}${suffix}`;
}

function render(file, files, assets) {
  const slugger = new GithubSlugger();
  const toc = [];
  const text = readFileSync("../../" + file, "utf8")
    .replace(/^---\n([\s\S]*?)\n---\n/, "```yaml\n$1\n```\n")
    .replace(/<!--([\s\S]*?)-->/g, "");
  const tokens = md.parse(text, {});
  let title = path.basename(file, ".md");
  for (const [i, token] of tokens.entries()) {
    if (token.type === "heading_open") {
      const label = tokens[i + 1].children.map((t) => t.content).join("");
      const id = slugger.slug(label);
      token.attrSet("id", id);
      if (token.tag === "h1") title = label;
      if (token.tag === "h2") toc.push(`<a href="#${id}">${escape(label)}</a>`);
    }
    for (const child of token.children ?? []) {
      if (child.type === "link_open")
        child.attrSet("href", linkTo(child.attrGet("href"), file, files));
      if (child.type === "image") {
        const src = child.attrGet("src");
        if (/^https?:/i.test(src)) continue;
        const target = path.join(path.dirname(file), src);
        if (!files.has(target))
          throw Error("Unknown documentation image " + target);
        const name = path.basename(target);
        cpSync("../../" + target, assets + "/" + name);
        child.attrSet(
          "src",
          path.relative(path.dirname(route(file)), "images/" + name),
        );
      }
    }
  }
  const up = "../".repeat(route(file).split("/").length - 1);
  const article = md.renderer
    .render(tokens, md.options, {
      assets,
      up,
      name: route(file).replaceAll("/", "-"),
    })
    .replace(/[ \t]+$/gm, "");
  return {
    file,
    title,
    body: `<div class="wrap reader">
    <aside><a href="${up}index.html">← All documentation</a>
      <a class="source" href="${source(file)}">View on GitHub ↗</a>
${toc.length ? "<h2>On this page</h2>" + toc.join("") : ""}
    </aside>
    <article class="markdown"><p class="filepath">${escape(file)}</p>${article}</article>
  </div>`,
  };
}

const fence = md.renderer.rules.fence;
md.renderer.rules.fence = (tokens, i, options, env, self) => {
  const raw = fence(tokens, i, options, env, self);
  if (tokens[i].info.trim() !== "mermaid") return raw;
  const name = env.name + "-" + i + ".svg";
  const svg = renderMermaidSVG(tokens[i].content, {
    bg: "#f5f8ff",
    fg: "#0c1935",
    accent: "#264ee7",
  });
  writeFileSync(
    env.assets + "/" + name,
    svg.replace(/^\s*@import .*$/gm, "").replace(/[ \t]+$/gm, ""),
  );
  return `<a href="${env.up}images/${name}"><img alt="Architecture diagram, open full size" src="${env.up}images/${name}"></a><details><summary>Diagram source</summary>${raw}</details>`;
};

export function documentation(out, page) {
  // Only publish tracked Markdown. A local checkout may contain private models.
  const files = new Set(
    execFileSync("git", ["ls-files", "-z"], {
      cwd: "../..",
      encoding: "utf8",
      maxBuffer: 8 * 1024 * 1024,
    }).split("\0"),
  );
  const assets = out + "/documentation/images";
  mkdirSync(assets, { recursive: true });
  const pages = [];
  for (const file of files) {
    if (!/\.md$/i.test(file)) continue;
    const { title, body } = render(file, files, assets);
    page("documentation/" + route(file), title, body);
    pages.push({ title, file });
  }
  const sections = [
    "Guides",
    "Examples",
    "ArchiMate reference",
    "Project",
    "Templates and skills",
  ].map((group) => {
    const cards = pages
      .filter((doc) => category(doc.file) === group)
      .sort((a, b) => a.title.localeCompare(b.title, "en"))
      .map(
        ({ title, file }) =>
          `<a href="${route(file)}"><strong>${escape(title)}</strong><small>${escape(file)}</small></a>`,
      );
    return `<section><h2>${group}</h2><div class="catalog">${cards.join("")}</div></section>`;
  });
  page(
    "documentation/index.html",
    "Documentation",
    `<div class="wrap block library">
    <p class="eyebrow">ArchiYAML library</p><h1>Documentation</h1>
    <p class="intro-text">Start with <a href="docs/getting-started.html">your first diagram</a>, look up a <a href="docs/commands.html">command</a> or browse the <a href="docs/kinds/README.html">ArchiMate reference</a>.</p>
    <label hidden>Search by title or file path<input type="search" placeholder="Search guides, concepts and files…" /></label>
    <p role="status">${pages.length} documents</p>${sections.join("")}</div>`,
  );
}
