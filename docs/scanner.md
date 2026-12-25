# Scan a project with ArchiYAML

Run `archiyaml scan` in a source directory to see which components provide services, which UIs consume them and which data their functions access. The scanner works offline. It reads files without importing application modules, running builds or installing packages.

## First scan

```sh
archiyaml scan . --dry-run
archiyaml scan
archiyaml validate --strict
archiyaml diagram --viewpoint application
```

The preview prints validated JSON. The second command writes `architecture.yaml` and `elements/` in the source root. If either exists, scan into a new directory with `archiyaml scan . -o review`. Open that directory in the viewer or run `archiyaml explore` from it. Check the [migration guide](migration.md#upgrade-the-scanner-from-260-to-261) if your scripts expect a package inventory under `architecture/`.

## Example

In an empty directory, make these four files. The snippets provide enough information for static analysis. You do not need a running Python service or a React build.

### `Orders/requirements.txt`

```text
fastapi
```

### `Orders/main.py`

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class OrderDto(BaseModel):
    id: int


@app.get("/api/orders/{id}", response_model=OrderDto)
def retrieve_order(id: int):
    return OrderDto(id=id)
```

### `web/package.json`

```json
{"name":"Storefront","dependencies":{"react":"18"}}
```

### `web/cart.jsx`

```jsx
export const loadOrder = () => fetch("/api/orders/42");
```

Run the [first scan](#first-scan) from the directory containing `Orders/` and `web/`. The CLI produces three views. The application view has nine elements and ten relationships.

### Application Structure viewpoint

```mermaid
flowchart LR
  n0["Orders service"]
  n1["Storefront user interaction"]
  n2["Orders"]
  n3["Storefront"]
  n4["OrderDto"]
  n5["Retrieve orders"]
  n6["Present orders"]
  n7["Orders HTTP API"]
  n8["Storefront UI"]
  n2 -->|Composition| n7
  n2 -->|Assignment| n5
  n5 -->|Realization| n0
  n7 -->|Assignment| n0
  n5 -->|Access| n4
  n0 -->|Serving| n3
  n3 -->|Composition| n8
  n3 -->|Assignment| n6
  n6 -->|Realization| n1
  n8 -->|Assignment| n1
```

The Storefront requests order 42. The scanner matches the HTTP method and parameterized path to the Orders endpoint. **Serving** points from the Orders service to Storefront. The Retrieve orders function realizes the service and accesses the declared response type, OrderDto. The Orders HTTP API interface exposes the service.

Use `archiyaml diagram --viewpoint technology` to see Python and React support. Select `overview` to include the connections from technology services to components.

## Source patterns

These examples show the kind of evidence the scanner can recognize. Use the manifest and source files together in the same project.

| Project | Manifest | Example source | Interpretation |
| --- | --- | --- | --- |
| .NET | `Orders.csproj` | `app.MapGet("/api/orders", ListOrders);` | An Orders API resource |
| Java | `pom.xml` or `build.gradle.kts` | `@GetMapping("/api/orders")` | A retrieval operation |
| Python | `requirements.txt` or `pyproject.toml` | `@shared_task` above `def deliver_order(message: OrderEvent):` | A background function accessing OrderEvent |
| Go | `go.mod` | `http.HandleFunc("GET /api/orders", list)` | An HTTP handler |
| Node.js | `package.json` | `app.post("/api/orders", create)` | An order submission operation |
| React | `package.json` with React | `fetch("/api/orders/42")` | A request from the UI |
| Angular | `angular.json` | `this.http.get<Order[]>("/api/orders")` | A typed request from the UI |

## Review the interpretation

- **Missing connection** — Check that the provider and consumer are in the same scan, with distinct project boundaries. The scanner skips ambiguous providers. Dynamic URLs and custom routing wrappers may prevent matches.
- **Unexpected connection** — Compare the HTTP method and route in the source. The scanner ignores host names and query strings, so a third-party endpoint can resemble a local one. The diagram cannot establish actual network traffic.
- **Inferred data** — When the response type is unclear, the scanner can use the resource name. Review the element description before treating it as a data contract.
- **Large repository** — The scanner favors connected projects and a mix of UI, API and worker roles. It details up to eight projects and summarizes additional active projects. It groups operations into at most three responsibilities per API or worker boundary. Scan a smaller directory to inspect one subsystem.
- **Missing source** — Source analysis skips symlinks, common build, test and generated files, non-UTF-8 files and files over 2 MB. Without manifests it estimates projects by language.

For dependency analysis, choose `--packages` to include external packages or `--local-only` for local references. Both select the inventory view. See the [terminal guide](cli.md#scan-a-codebase) for more examples.
