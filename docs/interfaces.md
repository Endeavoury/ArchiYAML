# Library and integration contracts

## Python

```python
import archyaml as arch

path = "examples/orders.yaml"
data = arch.load(path)
report = arch.validate(data, strict=True, file=path)
if report["errors"]:
    raise ValueError(report)
print(arch.export_json(arch.resolve_view(data, "overview")), end="")
```

`load(path)` expands an [Architecture or compact v2 project](../project.schema.json) and its [element files](../element.schema.json) into the self-contained [v1 model](../model.schema.json). See the [resource field mapping](resources.md) for metadata and ownership. It converts node filenames to ID references and preserves presentation metadata. For a single view, use `data = arch.load(path, view="overview")`, then `arch.validate(data, partial=True)` and `arch.resolve_view(data, "overview")`. Partial validation skips the minimum junction degree because the view can hide incident edges. Use full validation for global checks. It raises `ValueError` on invalid input or `OSError` on file errors. Validate the returned data before calling queries. Missing lookup IDs raise `KeyError`. Lists preserve input order. `export_json(data)` returns JSON text with sorted keys, two-space indentation and a final newline.

| Call | JSON result |
| --- | --- |
| `validate(data, strict=False, file="<memory>")` | Object with `errors` and `warnings` arrays of diagnostic strings |
| `list_types()` | [Catalog](../catalog.schema.json) including examples and endpoints |
| `describe_kind(kind)` | A single [kind description](../kinds.json) by name or exact catalog URI |
| `with_kind_context(data)` | Object with `data` and a `kinds` lookup table for a loaded model or resolved view |
| `get_element(data, ident)` | One element or junction from the model |
| `get_neighbors(data, ident)` | Array of `{"ref":"fulfill","relationship":"supports"}` records for incident links in either direction. A relationship ID can also be an Association endpoint. |
| `list_views(data)` | Array of objects with string `id` and `name` |
| `resolve_view(data, ident)` | [Resolved view](../resolved.schema.json) |
| `export_json(data)` | Serialized input, for example [orders.json](../examples/orders.json) |

## Kind context

A resource uses `kind: ApplicationService`. Its normalized record uses `type: ApplicationService`. Both values are keys into [kinds.json](../kinds.json). The index covers 60 elements, two junction variants, 11 relationships and the ArchiYAML resources `Architecture` and `View`.

```python
import archyaml as arch

model = arch.load("examples/orders.yaml")
assert not arch.validate(model, strict=True)["errors"]
view = arch.resolve_view(model, "overview")
bundle = arch.with_kind_context(view)
for link in bundle["data"]["relationships"]:
    info = bundle["kinds"][link["type"]]
    print(link["source"], info["sourceRole"], link["target"], info["targetRole"])
# tracking provider fulfill consumer
```

The `data` member retains the original model or resolved view. The `kinds` member contains each used kind once. Use `Architecture` for model metadata and `View` for view records. For a type comparison, `contrastDefinition` is available even when the comparison kind is absent from the model.

| Fields | Interpretation |
| --- | --- |
| `kind`, `uri`, `language`, `version` | Exact name, offline identifier and vocabulary version |
| `category`, `group`, `layer`, `role` | Record category, organizational grouping, applicable layer and ArchiYAML semantic label |
| `label`, `definition`, `question`, `example` | Readable name, meaning, selection question and example |
| `contrast`, `contrastDefinition` | A similar kind and its meaning, for disambiguation |
| `source` | Publisher, N221 document code and one-based PDF page for ArchiMate kinds |
| `sourceRole`, `targetRole`, `direction`, `attributes` | Relationship endpoint meanings, semantic direction and supported fields |
| `sameRelationshipType` | Junction branches share a relationship type |

Relationship direction describes the stored endpoints. Access always lists the accessor first, including reads. Association is undirected unless `directed` is true. Example endpoints illustrate one use. Consult [rules.yaml](../rules.yaml) and validation diagnostics for legality.

Generated resource schemas include a titled, described constant and an `x-archyaml-kind` URI for each `kind` alternative. Generated templates also carry `metadata.annotations["archyaml.io/kind-ref"]`. The annotation is optional. When present it must match the declared kind. Pass that URI to `describe_kind` or `archyaml describe` for an offline lookup. Change the instance description freely without affecting the catalog definition. No network request or local PDF is needed.

## Rendering boundary

A [resolved view](../examples/overview.json) carries `format`, `archimate`, `model`, `elements`, `relationships` and a single `view`. The first five fields use the [model schema](../model.schema.json). The two arrays contain only selected records, ordered by the corresponding view references. The view retains all presentation fields. Join `view.nodes[].ref` and `view.edges[].ref` to record IDs. Resolution copies data and leaves the source unchanged.

Implement the `archyaml.Renderer` protocol with `render(self, view: dict) -> bytes`. Accept the resolved object, lay out missing coordinates, honor supplied bounds and routes and return document bytes. Renderers own style interpretation and output media type.

## Proposed read-only Model Context Protocol

These are future interfaces. Each request reads one validated snapshot. Resource responses contain JSON matching the indicated schemas.

| Example URI | Response |
| --- | --- |
| `archyaml://catalog/types` | Catalog |
| `archyaml://workspace/examples/orders.yaml` | Model |
| `archyaml://workspace/examples/orders.yaml#overview` | Resolved view |

Use closed input objects. In the following signatures, `path` is a required workspace-relative YAML filename, `id` is a required v1 ID and `strict?` is an optional boolean defaulting to false. Output records follow the Python table. Wrap arrays in an object with an `items` field.

| Tool | Input fields | Output schema |
| --- | --- | --- |
| `list_types` | `{}` | Catalog |
| `validate` | `{path, strict?}` | Diagnostics |
| `get_element` | `{path, id}` | Model elements item |
| `get_neighbors` | `{path, id}` | `{items: [{ref: ID, relationship: ID}]}` |
| `list_views` | `{path}` | `{items: [{id: ID, name: string}]}` |
| `resolve_view` | `{path, id}` | Resolved view |
| `export_json` | `{path}` | Model object decoded from exported text |

Allow only regular `.yaml` and `.yml` files under a configured workspace root. Apply the same restrictions to every referenced element file. Decode URI paths once, reject absolute paths, traversal, backslashes, symlinks, remote URLs and unsupported schemes. Open relative to a trusted directory handle without following links and enforce size and nesting limits. Never execute model contents or expose write operations.

Reject malformed arguments as invalid parameters. Return tool execution failures with `isError: true` and a structured `{code, message, path?, field?, id?}` payload. Use `access_denied`, `not_found`, `invalid_yaml` or `invalid_model`. Include only relative paths. For validation calls return the diagnostic arrays so callers can display multiple issues. Surface unchecked warnings alongside query results in response metadata.
