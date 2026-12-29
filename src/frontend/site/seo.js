import { writeFileSync } from "node:fs";

const origin = "https://archiyaml.com/";
const urls = new Set([origin]);
const escape = (value) =>
  value
    .replaceAll("&", "&amp;")
    .replaceAll('"', "&quot;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");

export function metadata(file, title, summary) {
  const url = new URL(file.replace(/index\.html$/, ""), origin).href;
  urls.add(url);
  const text = summary.replace(/\s+/g, " ").trim();
  const description = escape(
    text.length <= 165 ? text : text.slice(0, 162).replace(/\s+\S*$/, "") + "…",
  );
  const name = escape(title);
  return `<title>${name}</title>
    <link rel="canonical" href="${url}" />
    <meta name="description" content="${description}" />
    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="ArchiYAML" />
    <meta property="og:title" content="${name}" />
    <meta property="og:description" content="${description}" />
    <meta property="og:url" content="${url}" />
    <meta name="twitter:card" content="summary" />`;
}

export function sitemap(out) {
  const entries = [...urls]
    .sort()
    .map((url) => "  <url><loc>" + escape(url) + "</loc></url>");
  writeFileSync(
    out + "/sitemap.xml",
    `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${entries.join("\n")}
</urlset>
`,
  );
}
