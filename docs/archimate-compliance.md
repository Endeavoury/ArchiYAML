# ArchiMate coverage and limitations

ArchiYAML models concepts from ArchiMate® 3.2. It is an independent implementation. No certification or endorsement by The Open Group is claimed. Use the [evidence guide](sources.md) to understand the sources behind each check.

## What the validator checks

| Area | Coverage |
| --- | --- |
| Vocabulary | The [catalog](../src/contract/catalog.yaml) distinguishes 60 element kinds, two junction variants and 11 relationship kinds. |
| Document structure | JSON schemas and Python checks cover fields, identifiers, element filenames and references. |
| Relationships | The [rule table](../src/contract/rules.yaml) records 260 source-type, relationship-type and target-type combinations. It allows 250 and denies 10. |
| Views | Checks include referenced nodes and visible edge endpoints. Viewpoint labels describe intent. They do not enforce complete viewpoint rules. |
| Exchange | YAML resources and exported JSON use ArchiYAML's formats. A [flat XML subset](governance.md#exchange-xml) supports interchange. |

## Reading a validation result

| Combination | Ordinary validation | Strict validation |
| --- | --- | --- |
| Explicitly allowed | Accepted if structural checks pass | Same |
| Explicitly denied | Error | Error |
| Missing from the table | Warning | Error |

For example, an `ApplicationService` can serve a `BusinessProcess` in the checked subset. The reverse claim needs its own evidence. The validator does not infer a rule by reversing endpoints.

```sh
archiyaml describe Serving
archiyaml validate tests/fixtures/orders.yaml --strict
```

A strict pass establishes coverage for the submitted triples. It cannot certify a system design, derive every indirect relationship or verify the real-world accuracy of model statements.

## Extending coverage

Document the exact triple, direction and evidence. Follow the [contract update procedure](CONTRIBUTING.md#update-the-yaml-contract) and compare the result with the [pinned implementation matrix](sources.md#relationship-evidence). Include regression cases for the new verdict and for nearby combinations that should remain unchecked.
