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
// GitHub templates use standalone comments as prompts for contributors.
// Consume the block without joining the text on either side. Code fences and
// indented examples have already been handled by the Markdown parser.
md.block.ruler.before("paragraph", "template_comment", (state, start, end) => {
  const offset = state.bMarks[start] + state.tShift[start];
  if (!state.src.startsWith("<!--", offset)) return false;
  const close = state.src.indexOf("-->", offset + 4);
  if (close < 0) return false;
  let line = start;
  while (line < end && state.eMarks[line] < close + 3) line++;
  if (line === end || state.src.slice(close + 3, state.eMarks[line]).trim())
    return false;
  state.line = line + 1;
  return true;
});
const escape = md.utils.escapeHtml;
const route = (file) =>
  file === "docs/README.md"
    ? "index.html"
    : file.replace(/^\.github\//, "github/").replace(/\.md$/i, ".html");
const source = (file) => github + "/blob/master/" + file;

const sections = [
  {
    title: "Guides",
    icon: "book",
    topics: {
      "Getting started": [
        "docs/README",
        "README",
        "docs/installation",
        "docs/getting-started",
        "docs/glossary",
      ],
      "Modeling in YAML": [
        "docs/modeling-guidelines",
        "docs/resources",
        "docs/governance",
      ],
      "Example projects": [
        "docs/examples",
        "example/google/README",
        "example/intelligence/README",
        "DISCLAIMER",
      ],
      "Viewer & workspace": ["docs/viewer", "docs/workspace"],
      "CLI & scanner": ["docs/cli", "docs/scanner", "docs/commands"],
      "API & integrations": ["docs/interfaces", "docs/api", "docs/mcp"],
      "AI assistants": [
        "docs/chat",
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
      "Help & troubleshooting": ["FAQ", "docs/troubleshooting", "SUPPORT"],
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

function topicList(topic, docs, current) {
  if (!docs.length) return "";
  const links = docs.map(
    ({ title, file }) =>
      `<a href="${current.up + route(file)}"${file === current.file ? ' aria-current="page"' : ""}><strong>${escape(title)}</strong><small>${escape(file)}</small></a>`,
  );
  const id = topicId(topic);
  return `<details data-topic="${id}"${current.index ? ` id="${id}"` : ""}${topic === current.topic ? " open" : ""}>
    <summary><span>${escape(topic)}</span><small>${docs.length}</small></summary>
    <div class="catalog">${links.join("\n")}</div>
  </details>`;
}

function viewer(current, groups, count) {
  const { up, file, topic, toc, article } = current;
  const parent =
    file.startsWith("docs/kinds/") && file !== "docs/kinds/README.md"
      ? ["docs/kinds/README.html", "ArchiMate examples"]
      : ["README.html", "ArchiYAML overview"];
  const tree = groups.map(
    ({ title, icon, lists }) =>
      `<section><h2><svg aria-hidden="true"><use href="${up}../site/icons.svg#${icon}"/></svg>${title}</h2>${lists.map(([topic, docs]) => topicList(topic, docs, current)).join("")}</section>`,
  );
  const siblings = groups
    .flatMap((group) => group.lists)
    .find(([name]) => name === topic)[1];
  const position = siblings.indexOf(current);
  const related = [
    [siblings[position - 1], "Previous"],
    [siblings[position + 1], "Next"],
  ]
    .filter(([doc]) => doc)
    .map(
      ([doc, label]) =>
        `<a href="${up + route(doc.file)}"><small>${label}</small>${escape(doc.title)}</a>`,
    );
  return `<div class="wrap reader">
    <aside aria-label="Documentation navigation">
      <details class="browse" open>
        <summary>Browse documentation</summary>
        <div class="library" role="navigation" aria-label="Documentation">
          <div class="search-bar">
            <label hidden><svg aria-hidden="true"><use href="${up}../site/icons.svg#search"/></svg><input type="search" aria-label="Search by topic, title or file path" placeholder="Search documentation" /></label>
            <p role="status">${count} documents</p>
          </div>
          <div class="parents">
            <a href="${up}index.html">Documentation</a>
            ${file === "README.md" ? "" : `<a href="${up + parent[0]}">${parent[1]}</a>`}
          </div>
          <div class="shelves">${tree.join("")}</div>
        </div>
      </details>
    </aside>
    <div class="reading" tabindex="-1">
      <div class="doc-meta">
        <a href="${up}index.html#${topicId(topic)}">${escape(topic)}</a>
        <a class="source" href="${source(file)}">View on GitHub ↗</a>
      </div>
      ${toc.length ? '<details class="outline"><summary>On this page</summary>' + toc.map(({ id, label }) => `<a href="#${escape(id)}">${escape(label)}</a>`).join("") + "</details>" : ""}
      <article class="markdown"><p class="filepath">${escape(file)}</p>${article}</article>
      ${related.length ? `<div class="doc-steps" aria-label="Related documents" role="navigation">${related.join("")}</div>` : ""}
    </div>
  </div>`.replace(/[ \t]+$/gm, "");
}

function linkTo(href, file, files, dest) {
  if (/^(?:[a-z]+:|[/#])/i.test(href)) return href;
  const [ref, suffix = ""] = href.split(/([?#].*)/);
  const target = path.join(path.dirname(file), decodeURIComponent(ref));
  if (files.has(target) && /\.md$/i.test(target))
    return path.relative(path.dirname(dest), route(target)) + suffix;
  const directory = statSync("../../" + target, {
    throwIfNoEntry: false,
  })?.isDirectory();
  return `${github}/${directory ? "tree" : "blob"}/master/${encodeURI(target)}${suffix}`;
}

export function renderDocument(markdown, file, files, assets, topic) {
  const index = file === "docs/README.md";
  const dest = index ? "index.html" : route(file);
  const slugger = new GithubSlugger();
  const toc = [];
  const text = markdown.replace(
    /^---\n([\s\S]*?)\n---\n/,
    "```yaml\n$1\n```\n",
  );
  const tokens = md.parse(text, {});
  let title = path.basename(file, ".md");
  for (const [i, token] of tokens.entries()) {
    if (token.type === "heading_open") {
      const label = tokens[i + 1].children.map((t) => t.content).join("");
      const id = slugger.slug(label);
      token.attrSet("id", id);
      if (token.tag === "h1") title = label;
      if (token.tag === "h2") toc.push({ id, label });
    }
    for (const child of token.children ?? []) {
      if (child.type === "link_open")
        child.attrSet("href", linkTo(child.attrGet("href"), file, files, dest));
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
          path.relative(path.dirname(dest), "images/" + name),
        );
      }
    }
  }
  const up = "../".repeat(dest.split("/").length - 1);
  const article = md.renderer
    .render(tokens, md.options, {
      assets,
      up,
      name: route(file).replaceAll("/", "-"),
    })
    .replace(/[ \t]+$/gm, "");
  const intro = tokens.find(
    (t, i) =>
      t.type === "inline" &&
      tokens[i - 1]?.type === "paragraph_open" &&
      !t.content.includes(" · ") &&
      !t.content.startsWith("[") &&
      !t.content.startsWith("![") &&
      t.content.length > 50,
  );
  const summary =
    intro?.children.map((t) => t.content).join("") ||
    [title, topic, ...toc.slice(0, 3).map(({ label }) => label)].join(" · ");
  return { file, title, up, toc, topic, article, index, summary };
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
    const markdown = readFileSync("../../" + file, "utf8");
    pages.push(renderDocument(markdown, file, files, assets, topic));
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
      return [topic, docs];
    });
    return { title, icon, lists };
  });
  for (const doc of pages) {
    page(
      "documentation/" + (doc.index ? "index.html" : route(doc.file)),
      doc.index ? "Documentation" : doc.title,
      viewer(doc, groups, pages.length),
      doc.summary,
    );
  }
}
