# ArchiYAML glossary

Look up the terms used in ArchiYAML projects, from elements and relationships to views, workspaces and export formats.

| Term | Meaning in this repository |
| --- | --- |
| Architecture level | A view label that groups diagrams by enterprise, domain, solution or system concerns. |
| Catalog | The [source vocabulary](../src/contract/catalog.yaml) used for kind descriptions and templates. |
| Edge | A relationship selected for display in a view. |
| Element | A reusable model record such as a business process, application service or node. |
| Export | A self-contained representation of a model that can be read without opening individual element files. |
| ID | The stable identifier used in references and links. A display title can change independently. |
| Junction | An AND or OR connector that joins relationships of the same kind. |
| Kind | The type of a resource, such as `Architecture`, `ApplicationService` or `Serving`. |
| Manifest | The top-level project YAML containing model metadata, the element directory, relationships and views. |
| MCP | Model Context Protocol. The [MCP server](mcp.md) lets clients query mounted projects. |
| Node | In a view, a selected element. The capitalized kind `Node` also denotes a technology concept. |
| Relationship | A typed connection with a source and target. Its meaning determines the endpoint order. |
| Resource | A versioned YAML document or embedded record with `apiVersion`, `kind`, `metadata` and `spec`. |
| Snapshot | A model read for one request or saved at export time. |
| Strict validation | Validation that also rejects relationship triples missing from the rule table. |
| Triple | A source kind, relationship kind and target kind in that order. |
| View | A named selection of nodes and edges with presentation settings. |
| Viewpoint | The perspective used to select and organize information for a reader. |
| Workspace | The directory of projects available to the API and MCP server. |

For examples, see the [modeling guidelines](modeling-guidelines.md) and [type reference](reference.md).
