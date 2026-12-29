# Library and integration contracts

Use ArchiYAML from Python, the command line or a service. This guide describes the data each interface accepts and returns.

## Python

```python
import archiyaml as arch

path = "tests/fixtures/orders.yaml"
data = arch.load(path)
report = arch.validate(data, strict=True, file=path)
if report["errors"]:
    raise ValueError(report)
print(arch.export_json(arch.resolve_view(data, "overview")), end="")
```

`load(path)` expands an [Architecture or compact v2 project](../src/contract/project.schema.json) and its [element files](../src/contract/element.schema.json) into the self-contained [v1 model](../src/contract/model.schema.json). See the [resource field mapping](resources.md) for metadata and ownership. It converts node filenames to ID references and preserves presentation metadata. For a single view, use `data = arch.load(path, view="overview")`, then `arch.validate(data, partial=True)` and `arch.resolve_view(data, "overview")`. Partial validation skips the minimum junction degree because the view can hide incident edges. Use full validation for global checks. It raises `ValueError` on invalid input or `OSError` on file errors. Validate the returned data before calling queries. Missing lookup IDs raise `KeyError`. Lists preserve input order. `export_json(data)` returns JSON text with sorted keys, two-space indentation and a final newline.

| Call | JSON result |
| --- | --- |
| `validate(data, strict=False, file="<memory>")` | Object with `errors` and `warnings` arrays of diagnostic strings |
| `list_types()` | [Catalog](../src/contract/catalog.schema.json) including examples and endpoints |
| `describe_kind(kind)` | A single [kind description](../src/contract/kinds.json) by name or exact catalog URI |
| `with_kind_context(data)` | Object with `data` and a `kinds` lookup table for a loaded model or resolved view |
| `get_element(data, ident)` | One element or junction from the model |
| `get_neighbors(data, ident)` | Array of `{"ref":"fulfill","relationship":"supports"}` records for incident links in either direction. A relationship ID can also be an Association endpoint. |
| `list_views(data)` | Array of objects with string `id`, `name` and optional `architecture` from view labels |
| `resolve_view(data, ident)` | [Resolved view](../src/contract/resolved.schema.json) |
| `export_json(data)` | Serialized input, for example [orders.json](../tests/fixtures/orders.json) |

## Kind context

A resource uses `kind: ApplicationService`. Its normalized record uses `type: ApplicationService`. Both values are keys into [kinds.json](../src/contract/kinds.json). The index covers 60 elements, two junction variants, 11 relationships and the ArchiYAML resources `Architecture` and `View`.

```python
import archiyaml as arch

model = arch.load("tests/fixtures/orders.yaml")
assert not arch.validate(model, strict=True)["errors"]
view = arch.resolve_view(model, "overview")
bundle = arch.with_kind_context(view)
for link in bundle["data"]["relationships"]:
    info = bundle["kinds"][link["type"]]
    print(link["source"], info["sourceRole"], link["target"], info["targetRole"])
# One line per relationship in the selected view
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

Relationship direction describes the stored endpoints. Access always lists the accessor first, including reads. Association is undirected unless `directed` is true. Example endpoints illustrate one use. Consult [rules.yaml](../src/contract/rules.yaml) and validation diagnostics for legality.

Generated resource schemas include a titled, described constant and an `x-archiyaml-kind` URI for each `kind` alternative. Generated templates also carry `metadata.annotations["archiyaml.io/kind-ref"]`. The annotation is optional. When present it must match the declared kind. Pass that URI to `describe_kind` or `archiyaml describe` for an offline lookup. Change the instance description freely without affecting the catalog definition. No network request or local PDF is needed.

## Rendering boundary

A [resolved view](../tests/fixtures/overview.json) carries `format`, `archimate`, `model`, `elements`, `relationships` and a single `view`. The first five fields use the [model schema](../src/contract/model.schema.json). The two arrays contain only selected records, ordered by the corresponding view references. The view retains all presentation fields. Join `view.nodes[].ref` and `view.edges[].ref` to record IDs. Resolution copies data and leaves the source unchanged.

Implement the `archiyaml.Renderer` protocol with `render(self, view: dict) -> bytes`. Accept the resolved object, lay out missing coordinates, honor supplied bounds and routes and return document bytes. Renderers own style interpretation and output media type.

## Model Context Protocol

The [read-only MCP service](mcp.md) runs alongside REST at `http://127.0.0.1:8000/mcp`. It exposes project discovery, search, one-hop graph traversal, resolved views, semantic kind definitions, validation and JSON snapshots.
