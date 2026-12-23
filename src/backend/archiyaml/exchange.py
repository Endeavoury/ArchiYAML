"""Flat diagram subset of the ArchiMate Model Exchange File Format 3.1."""

import json
import warnings
import xml.etree.ElementTree as ET

from . import list_types, validate

NS = "http://www.opengroup.org/xsd/archimate/3.0/"
TYPE = "{http://www.w3.org/2001/XMLSchema-instance}type"
EXTRA = "archiyaml.v1.fields"


def checked(model):
    errors = validate(model)["errors"]
    if errors:
        raise ValueError("\n".join(errors))
    return model


def export_xml(model):
    checked(model)
    root = ET.Element("model", {"xmlns": NS})

    def write(node, item):
        node.set("identifier", item["id"])
        for key, tag in (("name", "name"), ("description", "documentation")):
            if key in item:
                ET.SubElement(node, tag).text = item[key]
        extra = {
            k: v
            for k, v in item.items()
            if k
            not in ("id", "name", "description", "source", "target", "type", "group")
        }
        if extra:
            prop = ET.SubElement(
                ET.SubElement(node, "properties"),
                "property",
                propertyDefinitionRef="_archiyaml",
            )
            ET.SubElement(prop, "value").text = json.dumps(extra, ensure_ascii=False)

    write(root, model["model"])
    for section, tag in (("elements", "element"), ("relationships", "relationship")):
        if not model[section]:
            continue
        parent = ET.SubElement(root, section)
        for record in model[section]:
            item = ET.SubElement(parent, tag, {TYPE: record["type"]})
            write(item, record)
            for key in ("source", "target"):
                if key in record:
                    item.set(key, record[key])
            if "accessMode" in record:
                mode = record["accessMode"]
                item.set(
                    "accessType",
                    "Access" if mode == "unspecified" else mode[0].upper() + mode[1:],
                )
            if "directed" in record:
                item.set("isDirected", str(record["directed"]).lower())
            if "strength" in record:
                item.set("modifier", record["strength"])
    definition = ET.SubElement(
        ET.SubElement(root, "propertyDefinitions"),
        "propertyDefinition",
        identifier="_archiyaml",
        type="string",
    )
    ET.SubElement(definition, "name").text = EXTRA
    if model["views"]:
        diagrams = ET.SubElement(ET.SubElement(root, "views"), "diagrams")
        links = {r["id"]: r for r in model["relationships"]}
        for i, view in enumerate(model["views"]):
            node = ET.SubElement(diagrams, "view", {TYPE: "Diagram"})
            write(node, view)
            refs = {
                r["ref"]: f"_v{i}_{r['ref']}" for r in view["nodes"] + view["edges"]
            }
            for j, entry in enumerate(view["nodes"]):
                ref = entry["ref"]
                bounds = entry.get(
                    "bounds",
                    {
                        "x": 20 + 200 * (j % 4),
                        "y": 20 + 100 * (j // 4),
                        "width": 170,
                        "height": 70,
                    },
                )
                attrs = {
                    k: str(max(int(bounds[field]), minimum))
                    for k, field, minimum in (
                        ("x", "x", 0),
                        ("y", "y", 0),
                        ("w", "width", 1),
                        ("h", "height", 1),
                    )
                }
                ET.SubElement(
                    node,
                    "node",
                    {TYPE: "Element", **attrs},
                    identifier=refs[ref],
                    elementRef=ref,
                )
            for edge in view["edges"]:
                r = links[edge["ref"]]
                ET.SubElement(
                    node,
                    "connection",
                    {TYPE: "Relationship"},
                    identifier=refs[r["id"]],
                    relationshipRef=r["id"],
                    source=refs[r["source"]],
                    target=refs[r["target"]],
                )
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def import_xml(raw):
    text = raw.decode("utf-8-sig")
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise ValueError("DTD and entities are unsupported")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(str(exc)) from exc
    if root.tag != f"{{{NS}}}model":
        raise ValueError("Expected an ArchiMate exchange model")
    supported = {
        "model",
        "name",
        "documentation",
        "elements",
        "element",
        "relationships",
        "relationship",
        "views",
        "diagrams",
        "view",
        "node",
        "connection",
        "properties",
        "property",
        "value",
        "propertyDefinitions",
        "propertyDefinition",
    }
    skipped = set()
    attributes = {
        "identifier",
        TYPE,
        "source",
        "target",
        "propertyDefinitionRef",
        "accessType",
        "isDirected",
        "modifier",
        "viewpoint",
        "x",
        "y",
        "w",
        "h",
        "elementRef",
        "relationshipRef",
        "type",
    }
    for node in root.iter():
        skipped.update(set(node.attrib) - attributes)
        if node.tag.endswith("}propertyDefinition") and node.get("type") != "string":
            skipped.add("non-string property type")

        node.tag = node.tag.removeprefix("{" + NS + "}")
        if node.tag not in supported or (
            node.tag == "node" and any(n.tag.endswith("}node") for n in node)
        ):
            raise ValueError(f"Unsupported exchange content: {node.tag}")
    if skipped:
        warnings.warn(
            "Exchange metadata omitted: " + ", ".join(sorted(skipped)), stacklevel=2
        )
    definitions = {
        p.attrib["identifier"]: p.findtext("name")
        for p in root.findall("propertyDefinitions/propertyDefinition")
    }

    def read(node):
        item = {"id": node.attrib["identifier"]}
        for key, tag in (("name", "name"), ("description", "documentation")):
            if len(node.findall(tag)) > 1:
                raise ValueError("Choose one language before importing")
            if node.find(tag) is not None:
                item[key] = node.findtext(tag)
        for p in node.findall("properties/property"):
            name = definitions[p.attrib["propertyDefinitionRef"]]
            if len(p.findall("value")) != 1:
                raise ValueError("Expected a single property value")
            value = p.findtext("value")
            if name == EXTRA:
                extra = json.loads(value)
                if not isinstance(extra, dict) or set(extra) & {
                    "id",
                    "name",
                    "type",
                    "group",
                    "source",
                    "target",
                }:
                    raise ValueError("Invalid ArchiYAML extension")
                if item.keys() & extra.keys():
                    raise ValueError("Duplicate field in ArchiYAML extension")
                item.update(extra)
            else:
                props = item.setdefault("properties", {})
                if not isinstance(props, dict) or not name or name in props:
                    raise ValueError("Duplicate property")
                props[name] = value
        return item

    model = {
        "format": "architecture/v1",
        "archimate": "3.2",
        "model": read(root),
        "elements": [],
        "relationships": [],
        "views": [],
    }
    catalog = list_types()
    groups = {
        k: g
        for family in ("elements", "connectors")
        for g, items in catalog[family].items()
        for k in items
    }
    for node in root.findall("elements/element"):
        kind = node.attrib[TYPE].split(":")[-1]
        model["elements"].append({**read(node), "type": kind, "group": groups[kind]})
    for link in root.findall("relationships/relationship"):
        rel = {
            **read(link),
            "type": link.attrib[TYPE].split(":")[-1],
            "source": link.attrib["source"],
            "target": link.attrib["target"],
        }
        if "accessType" in link.attrib:
            mode = link.attrib["accessType"]
            if mode not in {"Read", "Write", "ReadWrite", "Access"}:
                raise ValueError("Unsupported access type")
            rel["accessMode"] = (
                "unspecified" if mode == "Access" else mode[:1].lower() + mode[1:]
            )
        if "isDirected" in link.attrib:
            if link.attrib["isDirected"] not in ("true", "false", "0", "1"):
                raise ValueError("Expected boolean isDirected")
            rel["directed"] = link.attrib["isDirected"] in ("true", "1")
        if "modifier" in link.attrib:
            rel["strength"] = link.attrib["modifier"]
        model["relationships"].append(rel)
    for view in root.findall("views/diagrams/view"):
        item = read(view)
        if "viewpoint" in view.attrib:
            item["viewpoint"] = view.attrib["viewpoint"]
        nodes = [
            {
                "ref": n.attrib["elementRef"],
                "bounds": {
                    key: int(n.attrib[attr])
                    for key, attr in zip(
                        ("x", "y", "width", "height"), "xywh", strict=True
                    )
                },
            }
            for n in view.findall("node")
        ]
        edges = [
            {"ref": e.attrib["relationshipRef"]} for e in view.findall("connection")
        ]
        for key, entries in (("nodes", nodes), ("edges", edges)):
            saved = item.setdefault(key, entries)
            if (
                not isinstance(saved, list)
                or any(not isinstance(r, dict) for r in saved)
                or [r.get("ref") for r in saved] != [r["ref"] for r in entries]
            ):
                raise ValueError(
                    "Diagram changed. Remove stale ArchiYAML extension before importing."
                )
        model["views"].append(item)
    return checked(model)
