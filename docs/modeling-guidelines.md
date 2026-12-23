# Modeling guidelines

Start with a reader's question. For “Which service helps a dispatcher fulfill an order?”, two elements and a single relationship are enough. Add deployment detail in a separate view when someone needs to locate the supporting system.

## Keep identity stable

Use one lowercase slug for the element ID and filename stem. Keep the reader-facing name in `metadata.title`. For example, [tracking.yaml](../tests/fixtures/enterprise-elements/tracking.yaml) uses `tracking` as its ID and **Order tracking** as its title. A title change leaves references intact.

Use the same element file in every relevant view. Keep layout, bendpoints and styling in the view. Store ownership and lifecycle on the element when known. Put public evidence in `metadata.links` and label assumptions in the description.

## Read the edge aloud

The service provides its functionality to the process. This relationship from the [delivery project](../tests/fixtures/enterprise.yaml) belongs under `spec.relationships`.

```yaml
- apiVersion: archiyaml/v1
  kind: Serving
  metadata:
    name: supports
    title: Provide live shipment updates
  spec:
    source: tracking
    target: fulfill
```

A view lists `tracking.yaml` and `fulfill.yaml` as nodes and `{ref: supports}` as an edge. Use `Flow` for what moves between participants and `Triggering` for what initiates a later activity. Check each direction with `archiyaml describe`.

## Choose a level

Set `metadata.labels.architecture` on a view. Reuse an element at the next level when it helps readers trace a decision.

| Value | Reader's question | Useful content |
| --- | --- | --- |
| `enterprise` | Why invest? | Objectives, capabilities and value streams |
| `domain` | Who performs the work? | Roles, processes and information |
| `solution` | Which services support it? | Applications, integration and requirements |
| `system` | Where does it run? | Components, interfaces, nodes and deployments |

## Review the result

```sh
archiyaml validate tests/fixtures/enterprise.yaml --strict
archiyaml view tests/fixtures/enterprise.yaml outcomes --json
```

Check that the view answers its question, both endpoints are visible and the source links support the claims. Validate the entire manifest as well as the selected view. See [resource examples](resources.md) and [validation limits](archimate-compliance.md).
