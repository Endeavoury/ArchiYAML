import assert from "node:assert/strict";
import { test } from "node:test";
import { JSDOM } from "jsdom";
import { renderDocument } from "../site/documentation.js";
import { metadata } from "../site/seo.js";

function render(markdown) {
  return renderDocument(markdown, "guide.md", new Set(), "", "Guides");
}

test("template comments disappear without joining paragraphs or altering code", () => {
  const { article } = render(
    [
      "Before",
      "",
      "<!-- hidden",
      "prompt -->",
      "",
      "After",
      "",
      "<!-- another prompt -->",
      "",
      "```html",
      "<!-- example -->",
      "```",
    ].join("\n"),
  );
  const doc = JSDOM.fragment(article);
  assert.deepEqual(
    [...doc.querySelectorAll("p")].map((p) => p.textContent),
    ["Before", "After"],
  );
  assert.equal(doc.querySelector("code").textContent, "<!-- example -->\n");
});

test("inline, incomplete and mixed markup stays inert and retains visible text", () => {
  for (const text of [
    "A <!-- note --> B",
    "<!-- unfinished",
    "<!-- note --> <b>visible</b>",
  ]) {
    const doc = JSDOM.fragment(render(text).article);
    assert.equal(doc.querySelector("p").textContent, text);
    assert.equal(doc.querySelector("b"), null);
  }
});

test("fallback descriptions use heading text and escape it only at output", () => {
  const { summary, toc } = render(
    '# Guide\n\n## **A & B** with `<tag>` and "quotes"',
  );
  assert.equal(toc[0].label, 'A & B with <tag> and "quotes"');
  assert.equal(summary, "Guide · Guides · " + toc[0].label);
  const head = JSDOM.fragment(metadata("guide.html", "Guide", summary));
  assert.equal(head.querySelector('meta[name="description"]').content, summary);
  assert.equal(head.querySelector("tag"), null);
});
