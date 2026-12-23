function canonical(value) {
  if (Array.isArray(value)) return value.map(canonical);
  if (value && typeof value === "object")
    return Object.fromEntries(
      Object.keys(value)
        .sort()
        .map((k) => [k, canonical(value[k])]),
    );
  return value;
}

export function differences(before, after) {
  const changes = [];
  for (const section of ["elements", "relationships", "views"]) {
    if (!Array.isArray(before?.[section]))
      throw Error("Choose JSON from archiyaml export.");
    const index = (rows) => new Map(rows.map((row) => [row.id, row]));
    const old = index(before[section]),
      current = index(after[section]);
    for (const id of new Set([...old.keys(), ...current.keys()])) {
      const a = old.get(id),
        b = current.get(id);
      if (!a || !b)
        changes.push({
          section,
          id,
          change: a ? "removed" : "added",
          fields: [],
        });
      else {
        const fields = [
          ...new Set([...Object.keys(a), ...Object.keys(b)]),
        ].filter(
          (k) =>
            JSON.stringify(canonical(a[k])) !== JSON.stringify(canonical(b[k])),
        );
        if (fields.length)
          changes.push({ section, id, change: "changed", fields });
      }
    }
  }
  return changes;
}
