# ArchiYAML roadmap

These proposals are open for discussion. They have no assigned release or delivery date. See the [changelog](CHANGELOG.md) for shipped work.

| Proposed improvement | User benefit | How to evaluate it |
| --- | --- | --- |
| Expand relationship coverage | Authors can resolve more warnings in strict mode. | Collect real examples of unchecked triples, verify evidence and add positive and negative fixtures for each new rule. |
| Explain validation errors in the viewer | A modeler can find the source of a broken view. | Starting with a missing node, identify the affected view, filename and suggested correction without reading a server log. |
| Improve diagram navigation | Readers can inspect relationships without a mouse. | Complete a journey from search to an element, a neighbor and another view using the keyboard. |
| Review model changes across releases | Teams can distinguish a display rename from a changed dependency. | Compare two exports by stable ID and report additions, removals and changed endpoints separately. |

## Propose a priority

Open a [feature request](https://github.com/Endeavoury/ArchiYAML/issues/new?template=feature_request.md) with the reader's question, a small example and a measurable outcome. Describe any effect on existing models. For changes to the file format, include a [decision record](docs/architecture-decisions.md).
