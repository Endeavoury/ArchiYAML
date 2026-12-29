import { cpSync, readFileSync } from "node:fs";
import { JSDOM } from "jsdom";
import MarkdownIt from "markdown-it";

const escape = new MarkdownIt().utils.escapeHtml;
const github = "https://github.com/Endeavoury/ArchiYAML";
const date = new Intl.DateTimeFormat("en-GB", {
  day: "numeric",
  month: "short",
  year: "numeric",
  timeZone: "UTC",
});
const icon = (id, up = "../") =>
  `<svg aria-hidden="true"><use href="${up}site/icons.svg#${id}"/></svg>`;
const download = (tag, name) =>
  `${github}/releases/download/${tag}/${encodeURIComponent(name)}`;

function fileLabel(name) {
  const platforms = [
    ["windows-x86_64", "Windows x64"],
    ["darwin-x86_64", "macOS Intel"],
    ["darwin-arm64", "macOS Apple silicon"],
    ["linux-x86_64", "Linux x64"],
  ];
  for (const [part, label] of platforms)
    if (name.includes(part))
      return label + (name.endsWith(".tar.gz") ? " archive" : "");
  if (name.endsWith(".whl")) return "Python wheel";
  if (name.endsWith(".vsix")) return "VS Code extension";
  if (name.endsWith(".tgz")) return "Helm chart";
  if (name.includes("-api-")) return "API container";
  if (name.includes("-web-")) return "Web container";
  if (name.includes("-claude-")) return "Claude Code skills";
  if (name.includes("-codex-")) return "Codex skills";
  return (
    {
      "archiyaml.rb": "Homebrew formula",
      "Endeavoury.ArchiYAML.yaml": "WinGet manifest",
      "images.txt": "Container digests",
      LICENSE: "License",
      SHA256SUMS: "SHA-256 checksums",
    }[name] || name
  );
}

function size(bytes) {
  if (bytes < 1024) return bytes + " B";
  if (bytes < 1048576) return Math.ceil(bytes / 1024) + " KiB";
  return (bytes / 1048576).toFixed(1) + " MiB";
}

// Reuse the rendered Markdown so release notes and documentation agree.
function versions(out, catalog) {
  const { document } = new JSDOM(
    readFileSync(out + "/documentation/CHANGELOG.html", "utf8"),
  ).window;
  const entries = [];
  for (const anchor of document.querySelectorAll(".markdown h2 > a")) {
    const version = anchor.textContent;
    const tag = anchor.href.split("/").at(-1);
    if (
      !/^\d+\.\d+\.\d+(?:-rc\.\d+)?$/.test(version) ||
      !["v" + version, "archiyaml-v" + version].includes(tag)
    )
      throw Error("Unexpected changelog version " + version);
    const release = catalog[tag];
    // A prepared changelog entry can precede publication of its packages.
    if (!release && anchor.href !== github + "/tree/" + tag) continue;
    const notes = document.createElement("div");
    for (
      let node = anchor.parentElement.nextElementSibling;
      node && node.tagName !== "H2";
      node = node.nextElementSibling
    )
      notes.append(node.cloneNode(true));
    for (const link of notes.querySelectorAll("a[href]")) {
      const href = link.getAttribute("href");
      if (!/^(?:[a-z]+:|[/#])/i.test(href))
        link.href = "../../documentation/" + href;
    }
    const summary =
      notes.querySelector("li, p")?.textContent || "View release notes.";
    const status = !release
      ? "Source only"
      : release.prerelease
        ? "Pre-release"
        : tag.startsWith("archiyaml-")
          ? "Reissued"
          : "Stable";
    entries.push({
      version,
      tag,
      notes: notes.innerHTML,
      keywords: notes.textContent.replace(/\s+/g, " ").trim(),
      summary,
      status,
      files: release?.files || {},
      published: release ? date.format(new Date(release.date)) : "",
    });
  }
  for (const tag of Object.keys(catalog)) {
    if (!entries.some((entry) => entry.tag === tag))
      throw Error("Missing changelog entry for " + tag);
  }
  return entries;
}

function fileLink(entry, name, featured = false) {
  return `<a class="release-file" href="${download(entry.tag, name)}">
    ${icon("download", featured ? "../" : "../../")}
    <span>${escape(fileLabel(name))}${featured ? "" : `<small>${escape(name)}</small>`}</span>
    <small>${size(entry.files[name])}</small></a>`;
}

function versionPage(entry) {
  const { version, tag, status, notes, files, published } = entry;
  const names = Object.keys(files);
  return `<section class="wrap block release-detail">
    <a class="release-back" href="../">← All releases</a>
    <p class="eyebrow">${status}${published ? " · " + published : ""}</p>
    <h1>ArchiYAML <span>${version}</span></h1>
    <div class="release-columns">
      <div>
        <h2>What changed</h2>
        <div class="markdown">${notes}</div>
        ${tag.startsWith("archiyaml-") ? '<p class="release-info">This historical version was repackaged under the ArchiYAML name. <a href="../../documentation/docs/releases.html#historical-builds">About reissued builds</a></p>' : ""}
        <div class="actions">
          <a class="button secondary" href="${github}/tree/${tag}">View source ${icon("github", "../../")}</a>
          ${names.length ? `<a href="${github}/releases/tag/${tag}">GitHub release ${icon("external", "../../")}</a>` : ""}
        </div>
      </div>
      <section id="downloads">
        <h2>Downloads</h2>
        ${
          names.length
            ? `<p>Check files against <a href="${download(tag, "SHA256SUMS")}">SHA256SUMS</a>. <a href="../../documentation/docs/releases.html#download-a-version">Verification guide</a></p>
        ${names.map((name) => fileLink(entry, name)).join("")}`
            : '<p>This tag has no published packages. <a href="../">Choose a packaged release</a> or download the source.</p>'
        }
        <a class="release-file" href="${github}/archive/refs/tags/${tag}.zip">${icon("code", "../../")} Source code (ZIP)</a>
      </section>
    </div>
  </section>`;
}

export function releases(out, page) {
  const snapshot = "../../releases/catalog.json";
  cpSync(snapshot, out + "/releases/catalog.json");
  const entries = versions(out, JSON.parse(readFileSync(snapshot, "utf8")));
  const latest = entries.find((entry) => entry.status === "Stable");
  const primary = Object.keys(latest.files).filter(
    (name) =>
      name.endsWith(".whl") ||
      /-(?:windows-x86_64\.exe|darwin-(?:arm64|x86_64)|linux-x86_64)$/.test(
        name,
      ),
  );
  const rows = entries.map((entry) => {
    const { version, status, summary, published } = entry;
    page(
      `releases/${version}/index.html`,
      "Release " + version,
      versionPage(entry).replace(/[ \t]+$/gm, ""),
      `ArchiYAML ${version}. ${summary}`,
    );
    const excerpt =
      summary.length > 140
        ? summary.slice(0, 137).replace(/\s+\S*$/, "") + "…"
        : summary;
    return `<a class="release-row" href="${version}/" data-notes="${escape(entry.keywords)}">
      <span><strong>v${version}</strong><small>${entry === latest ? "Latest" : status}</small></span>
      <span>${escape(excerpt)}</span>
      ${published ? `<time>${published}</time>` : "<span></span>"}${icon("arrow")}</a>`;
  });
  page(
    "releases/index.html",
    "Releases",
    `<section class="release-hero">
    <div class="wrap block">
      <div><p class="eyebrow">Latest stable · ${latest.published}</p>
        <h1>Releases</h1>
        <h2>ArchiYAML ${latest.version}</h2>
        <p class="intro-text">${escape(latest.summary)}</p>
        <div class="actions">
          <a class="button" href="${latest.version}/">Release notes ${icon("arrow")}</a>
          <a href="../documentation/docs/installation.html">Installation guide</a>
        </div>
      </div>
      <section class="release-panel">
        <h2>${icon("box")} Download v${latest.version}</h2>
        ${primary.map((name) => fileLink(latest, name, true)).join("")}
        <a href="${latest.version}/#downloads">All files and checksums ${icon("arrow")}</a>
      </section>
    </div>
  </section>
  <section class="wrap block release-history">
    <div class="release-toolbar"><h2>Version history</h2>
      <a href="../documentation/CHANGELOG.html">Full changelog ${icon("book")}</a>
      <label hidden>${icon("search")}<input type="search" aria-label="Filter releases" placeholder="Filter by version or keyword"></label>
    </div>
    <p role="status">${entries.length} versions</p>
    ${rows.join("")}
  </section>`,
    "Download ArchiYAML for Windows, Linux, macOS or Python. Browse the changelog, source code, checksums and installation files for every version.",
  );
}
