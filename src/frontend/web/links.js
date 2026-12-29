// IDs are stable across renames. A view hint preserves the diagram context.
export function linkFor(location, project, view, item, demoRoot = "") {
  const url = new URL(location.href);
  url.search = "";
  if (project) url.searchParams.set("project", project);
  const type = item?.group ? "element" : "relationship";
  if (demoRoot) {
    const target = new URL("view/" + view.id + "/", demoRoot);
    if (item) target.hash = type + "/" + item.id;
    return target.href;
  }
  url.hash = item ? `${type}/${item.id}?view=${view.id}` : `view/${view.id}`;
  return url.href;
}

export function resolveLink(hash, data, views, viewId = "") {
  const [path, query] = hash.slice(1).split("?");
  if (!path && viewId) return resolveLink("#view/" + viewId, data, views);
  if (!path) return { view: views[0] };
  // Older published URLs used just the view ID.
  const parts = path.split("/");
  if (parts.length === 1) parts.unshift("view");
  const [type, id] = parts;
  if (parts.length !== 2 || !id) throw Error("Invalid diagram link.");
  if (type === "view") {
    const view = views.find((v) => v.id === id);
    if (!view) throw Error("Unknown view: " + id);
    return { view };
  }
  if (type !== "element" && type !== "relationship")
    throw Error("Unknown link type.");
  const item = data[type + "s"].find((record) => record.id === id);
  if (!item) throw Error("Unknown " + type + ": " + id);
  const section = type === "element" ? "nodes" : "edges";
  const hint = new URLSearchParams(query).get("view") || viewId;
  const visible = views.filter((v) => v[section].some((r) => r.ref === id));
  return {
    view: visible.find((v) => v.id === hint) || visible[0] || views[0],
    item,
  };
}
