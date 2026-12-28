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
import GithubSlugger, { slug } from "github-slugger";
import { renderMermaidSVG } from "beautiful-mermaid";

const github = "https://github.com/Endeavoury/ArchiYAML";
const md = new MarkdownIt({ html: false });
const escape = md.utils.escapeHtml;
const route = (file) =>
  file.replace(/^\.github\//, "github/").replace(/\.md$/i, ".html");
const source = (file) => github + "/blob/master/" + file;

const sections = [
  {
    title: "Guides",
    icon: "book",
    topics: {
      "Getting started": [
        "README",
        "docs/installation",
        "docs/getting-started",
        "FAQ",
        "docs/glossary",
      ],
      "Modeling in YAML": [
        "docs/modeling-guidelines",
        "docs/resources",
        "docs/governance",
      ],
      "CLI & scanner": ["docs/cli", "docs/commands", "docs/scanner"],
      "Viewer & workspace": ["docs/viewer", "docs/workspace"],
      "Example projects": [
        "docs/examples",
        "example/google/README",
        "example/intelligence/README",
        "DISCLAIMER",
      ],
      "API & integrations": ["docs/interfaces", "docs/api", "docs/mcp"],
      "AI assistants": [
        "docs/ai-integration",
        "docs/demo/README",
        "src/skill/archiyaml/SKILL",
        "src/skill/archiyaml-context/SKILL",
      ],
      "Deployment & upgrades": [
        "docs/configuration",
        "docs/releases",
        "docs/compatibility",
        "docs/migration",
      ],
      "Help & troubleshooting": ["docs/troubleshooting", "SUPPORT"],
    },
  },
  {
    title: "ArchiMate reference",
    icon: "layers",
    topics: {
      "Types & coverage": [
        "docs/kinds/README",
        "docs/reference",
        "docs/archimate-compliance",
        "docs/sources",
      ],
      Motivation: "motivation",
      Strategy: "strategy",
      "Implementation & Migration": "implementation_migration",
      Business: "business",
      Application: "application",
      Technology: "technology",
      Physical: "physical",
      Composite: "composite",
      Junctions: "connector",
      Relationships: "relationship",
    },
  },
  {
    title: "Project",
    icon: "box",
    topics: {
      "Roadmap & changes": ["ROADMAP", "CHANGELOG"],
      "Architecture & decisions": [
        "ARCHITECTURE",
        "docs/architecture-decisions",
        "docs/decision-template",
      ],
      Contributing: [
        "docs/CONTRIBUTING",
        "AGENTS",
        "docs/testing",
        "docs/verification",
      ],
      "Security & accessibility": [
        "SECURITY",
        "docs/security-architecture",
        "ACCESSIBILITY",
      ],
      "Community & governance": [
        "GOVERNANCE",
        "MAINTAINERS",
        "CODE_OF_CONDUCT",
      ],
      "GitHub templates": [
        ".github/PULL_REQUEST_TEMPLATE",
        ".github/ISSUE_TEMPLATE/bug_report",
        ".github/ISSUE_TEMPLATE/documentation",
        ".github/ISSUE_TEMPLATE/feature_request",
      ],
      "License & credits": ["LICENSE", "ACKNOWLEDGEMENTS"],
      "Other files": [],
    },
  },
];

// The same catalog that validates models determines each type's layer.
function documentTopics() {
  const kinds = JSON.parse(readFileSync("../contract/kinds.json", "utf8"));
  const topics = new Map();
  for (const section of sections) {
    for (const [topic, members] of Object.entries(section.topics)) {
      if (Array.isArray(members)) {
        for (const path of members) topics.set(path + ".md", topic);
      } else {
        for (const [name, kind] of Object.entries(kinds)) {
          if (kind.group === members || kind.category === members)
            topics.set("docs/kinds/" + name + "/README.md", topic);
        }
      }
    }
  }
  return topics;
}

const topicId = (topic) => slug(topic.replaceAll(" & ", " "));

function topicList(topic, docs) {
  if (!docs.length) return "";
  const links = docs.map(
    ({ title, file }) =>
      `<a href="${route(file)}"><strong>${escape(title)}</strong><small>${escape(file)}</small></a>`,
  );
  return `<details id="${topicId(topic)}"${topic === "Getting started" ? " open" : ""}>
    <summary><span>${escape(topic)}</span><small>${docs.length}</small></summary>
    <div class="catalog">${links.join("")}</div>
  </details>`;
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

function render(file, files, assets, topic) {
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
    <aside><a href="${up}index.html#${topicId(topic)}">← ${escape(topic)}</a>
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
  const topics = documentTopics();
  const pages = [];
  for (const file of files) {
    if (!/\.md$/i.test(file)) continue;
    const topic = topics.get(file) ?? "Other files";
    const { title, body } = render(file, files, assets, topic);
    page("documentation/" + route(file), title, body);
    pages.push({ title, file, topic });
  }
  const groups = sections.map(({ title, icon, topics }) => {
    const lists = Object.entries(topics).map(([topic, members]) => {
      const docs = pages.filter((doc) => doc.topic === topic);
      if (Array.isArray(members) && members.length) {
        const order = members.map((path) => path + ".md");
        docs.sort((a, b) => order.indexOf(a.file) - order.indexOf(b.file));
      } else {
        docs.sort((a, b) => a.title.localeCompare(b.title, "en"));
      }
      return topicList(topic, docs);
    });
    return `<section><h2><svg aria-hidden="true"><use href="../site/icons.svg#${icon}"/></svg>${title}</h2>${lists.join("")}</section>`;
  });
  page(
    "documentation/index.html",
    "Documentation",
    `<div class="wrap block library">
    <h1>Documentation</h1>
    <p class="intro-text">Start with <a href="docs/getting-started.html">your first diagram</a>, look up a <a href="docs/commands.html">command</a> or browse the <a href="docs/kinds/README.html">ArchiMate reference</a>.</p>
    <div class="search-bar">
      <label hidden><svg aria-hidden="true"><use href="../site/icons.svg#search"/></svg><input type="search" aria-label="Search by topic, title or file path" placeholder="Search topics, titles and files…" /></label>
      <p role="status">${pages.length} documents</p>
    </div>
    <div class="shelves">${groups.join("")}</div></div>`,
  );
}
