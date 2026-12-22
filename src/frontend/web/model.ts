export type Fields = Record<string, unknown>;
export interface RecordInfo {
  id: string;
  name?: string;
  description?: string;
  metadata?: Fields & {
    labels?: Record<string, string>;
    links?: { title: string; url: string }[];
  };
  properties?: Fields;
}
export interface Concept extends RecordInfo {
  type: string;
  group?: string;
  source?: string;
  target?: string;
  directed?: boolean;
}
export interface View extends RecordInfo {
  name: string;
  nodes: { ref: string }[];
  edges: { ref: string }[];
  viewpoint?: string;
}
export interface Snapshot {
  revision?: number;
  editable?: boolean;
  chat?: boolean;
  data: {
    model: RecordInfo;
    elements: Concept[];
    relationships: Concept[];
    views: View[];
  };
  kinds: Record<string, { label: string; definition: string }>;
  warnings: string[];
}

export function groupBy<T>(items: T[], key: (item: T) => string) {
  const groups = new Map<string, T[]>();
  for (const item of items) {
    const id = key(item);
    if (!groups.has(id)) groups.set(id, []);
    groups.get(id)!.push(item);
  }
  return Array.from(groups, ([name, rows]) => ({ name, rows }));
}

export async function request<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  const response = await fetch(path, options);
  if (response.status === 413)
    throw Error("Choose a project folder smaller than 8 MB.");
  const json = await response.json();
  if (!response.ok && json.diagnostics?.length)
    throw Error(
      json.diagnostics
        .map(
          (d: {
            code: string;
            file: string;
            location: string;
            id?: string;
            message: string;
          }) =>
            `[${d.code}] ${d.file} ${d.location} ${d.id ?? ""} — ${d.message}`,
        )
        .join("\n"),
    );
  if (!response.ok) throw Error(json.error || "Unable to load model.");
  return json;
}

export async function readFiles(input: FileList) {
  const files = new Map<string, string>();
  let bytes = 0;
  for (const f of Array.from(input)) {
    const path = f.webkitRelativePath
      ? f.webkitRelativePath.split("/").slice(1).join("/")
      : f.name;
    if (!/^[^/]+(\/[^/]+)?\.ya?ml$/.test(path)) continue;
    bytes += f.size;
    if (bytes > 8 * 1024 * 1024 || files.size >= 1000)
      throw Error("Choose up to 1,000 YAML files totaling less than 8 MB.");
    files.set(path, await f.text());
  }
  const projects = Array.from(files.keys()).filter(
    (name) => !name.includes("/"),
  );
  if (!projects.length) throw Error("No top-level YAML project found.");
  return { projects, files: Object.fromEntries(files) };
}
