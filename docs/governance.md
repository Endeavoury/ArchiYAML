# Check quality and exchange models

## Apply a policy

Save the following as `standards.yaml` outside the mounted project directory.

```yaml
apiVersion: archiyaml/v1
kind: Policy
spec:
  rules:
    - id: service-owner
      appliesTo: ApplicationService
      severity: error
      required: [owner]
    - id: process-notes
      appliesTo: BusinessProcess
      severity: warning
      required: [description]
```

Run `archiyaml validate docs/demo/orders.yaml --policy standards.yaml --json`. Expect one error on `tracking` and one warning on `fulfill`. Errors return exit code 1. Use normalized field paths such as `properties.tier`. The aliases `owner`, `lifecycle` and `system` refer to metadata.

Set `ARCHIYAML_POLICY` to a trusted local file readable by the API process. In Docker, mount it read-only and use the container path. Open **Quality** on a mounted model or call `GET /api/projects/architecture.yaml/quality` or MCP `get_quality_report` with `path`. Both coverage measures divide the number of elements with a value by all elements, including junctions. Select a finding to inspect its record. Isolated elements have no incident relationships.

## Export a diagram

Open **Export** and choose **SVG** for a vector diagram. **PNG** and **PDF** include the entire view on a white background. The PDF embeds the same raster image. Large diagrams scale to fit 8,192 pixels per side and 24 megapixels overall.

## Exchange XML

```sh
archiyaml export-xml docs/demo/orders.yaml orders.xml
archiyaml import-xml orders.xml models/imported
archiyaml diff docs/demo/orders.yaml models/imported/architecture.yaml
```

The commands target a flat subset of the [ArchiMate exchange 3.1 diagram schema](https://www.opengroup.org/xsd/archimate/3.1/archimate3_Diagram.xsd). Use a new output file and directory. Keep source files for review. Validate external XML against the schema separately.

| Data | Mapping |
| --- | --- |
| Identity and semantics | ArchiYAML-compatible identifiers, kind names, source and target IDs, access mode, influence modifier and directed association |
| Text | One name and documentation string per record. Simple external properties import as strings. |
| Views | Flat diagram nodes and connections with one occurrence per record. Export rounds coordinates to nonnegative integers and supplies a grid when positions are absent. |
| ArchiYAML fields | A string property named `archiyaml.v1.fields` carries JSON for metadata, custom properties, layout and styles. The extension takes precedence on reimport for layout. Remove it before importing external layout edits. |

Nested nodes, folders, foreign elements, multiple translations and repeated occurrences are unsupported. XML import rejects unknown elements and DTDs. Language tags, external property types and vendor attributes are outside this mapping. Inspect the result before adopting it.
