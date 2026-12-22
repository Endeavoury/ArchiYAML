# Vocabulary and validation evidence

## Language scope

The Open Group's [ArchiMate 3.2 Specification Reference Cards, N221](https://barbierdarnal.com/Enterprise_Architect/Clinique/ArchiMate_3.2_Specification_notation.pdf) provide the vocabulary check. Page 2 groups the relationships and describes junctions. The element cards cover the 60 element names. The [full specification](https://pubs.opengroup.org/architecture/archimate32-doc/) required sign-in during verification. We did not independently verify every Appendix B cell against the normative text.

The catalog uses compact PascalCase type names. Its element entries hold a purpose and example name. Relationship entries hold a direction explanation, example source and target IDs, and optionally an attribute key. The endpoint map supplies type and display name. Attribute records define suggested values and any closed enumeration.

The organizational `physical` group belongs to Technology. Junctions are relationship connectors in the language. The project stores them in separate element files under `group: connector` with explicit `AndJunction` and `OrJunction` variants. The reference cards identify the common Junction concept. The split into two YAML names, ID syntax, attribute spellings and restricted strength scale are serialization choices. This format is independent of the Open Group exchange format.

## Kind definitions and provenance

The [kind index](../src/contract/kinds.json) is generated from [catalog.yaml](../src/contract/catalog.yaml). Its ArchiMate definitions are original summaries based on the supplied 14-page N221 personal edition (`n221p.pdf`, The Open Group, 2022). Page numbers include the cover. The PDF stays outside the repository.

| PDF pages | Concepts |
| --- | --- |
| 2 | Relationships and Junction, with AND and OR variants |
| 3–4 | Motivation |
| 5 | Strategy |
| 6–7 | Business |
| 8 | Application |
| 9–11 | Technology, including physical concepts on page 11 |
| 12 | Implementation and migration |
| 13 | Composite elements |

Questions, role labels, comparisons, examples and catalog URIs are ArchiYAML guidance. `Architecture` and `View` describe file structure and presentation in this project and have no N221 page attribution. The reference cards do not provide a complete relationship legality matrix.

## Relationship evidence

[Archi's 3.2 matrix](https://github.com/archimatetool/archi/blob/04778f21ada09447d6fc469598c5c620e9c2cd95/com.archimatetool.model/model/relationships.xml) and [letter key](https://github.com/archimatetool/archi/blob/04778f21ada09447d6fc469598c5c620e9c2cd95/com.archimatetool.model/model/relationships-keys.xml) provide a pinned implementation cross-check. This secondary source is the evidence level for the shipped rules.

Each [rules/v1 row](../src/contract/rules.yaml) records source type, relationship, target type, verdict and original cell letters. For example, the ApplicationService to BusinessProcess cell contains `fotv`. The letter `v` supports Serving. The BusinessProcess to BusinessObject cell contains `ao`, excluding Serving. Only explicit rows affect validation. Run `python tools/verify_rules.py` to compare every cell, verdict and type set with the pinned files. Routine validation works offline.

The table covers **260 triples** (250 allowed and 10 denied). Unlisted triples are unchecked, including combinations beyond the examples that may be legal or illegal. Strict success means every submitted triple has an allow row and structural validation passed. It gives no general conformance guarantee.

## Structural boundaries

- Junctions need at least two distinct incident links of one type. Both variants map to Junction in the matrix. Validation checks individual segments. It does not derive end-to-end paths or evaluate branch semantics.
- An Association may reference an existing relationship at one end. The other end must be a node. Self-reference and two relationship endpoints fail. The matrix uses the generic Relationship type. Showing such an Association requires showing the referenced edge and its endpoints.
- The validator does not infer derived relationships, detect all semantic cycles, check viewpoint-specific restrictions or evaluate custom styles and properties.
