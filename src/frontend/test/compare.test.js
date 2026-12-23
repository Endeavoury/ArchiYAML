import { test } from "node:test";
import assert from "node:assert/strict";
import { differences } from "../web/compare.js";

test("compare records by ID and ignore map order", () => {
  const view = {
    elements: [{ id: "x", name: "Order" }, { id: "old" }],
    relationships: [],
    views: [{ id: "v", nodes: [] }],
  };
  const next = {
    elements: [{ name: "Order", id: "x" }, { id: "new" }],
    relationships: [],
    views: [{ id: "v", nodes: [{ ref: "x" }] }],
  };
  assert.deepEqual(
    differences(view, next).map((x) => [x.change, x.id]),
    [
      ["removed", "old"],
      ["added", "new"],
      ["changed", "v"],
    ],
  );
  assert.throws(() => differences({}, view), /export/);
});
