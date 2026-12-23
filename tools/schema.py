from archiyaml.kinds import build_index
from archiyaml.resources import API_VERSION, CATALOG_FIELDS

DRAFT = "https://json-schema.org/draft/2020-12/schema"
text = {"type": "string", "pattern": r"\S"}
identifier = {
    "type": "string",
    "pattern": r"^[a-z][a-z0-9._-]*$",
    "not": {"pattern": r"\s"},
}
number = {"type": "number"}
positive = {**number, "exclusiveMinimum": 0}
bag = {"type": "object"}


def obj(fields, required=""):
    return {
        "type": "object",
        "properties": fields,
        "required": required.split(),
        "additionalProperties": False,
    }


def array(item):
    return {"type": "array", "items": item}


def mapping(item, pattern=r"^[A-Z][A-Za-z]+$"):
    return {
        "type": "object",
        "propertyNames": {"pattern": pattern},
        "additionalProperties": item,
        "minProperties": 1,
    }


def pair(low, high):
    return {**array(text), "minItems": low, "maxItems": high}


def registry():
    groups = r"^[a-z_]+$"
    guidance = {"role": text, "definition": text, "question": text, "contrast": text}
    semantic = obj(
        {
            **guidance,
            "page": {"type": "integer", "minimum": 2, "maximum": 13},
            "sourceRole": text,
            "targetRole": text,
        },
        "role definition question contrast page",
    )
    local = obj(
        {**guidance, "example": text}, "role definition question contrast example"
    )
    group_map = mapping(mapping(pair(2, 2)), groups)
    attr = obj(
        {
            "description": text,
            "enum": array(text),
            "example": {"type": ["string", "boolean"]},
        },
        "description example",
    )
    return {
        "$schema": DRAFT,
        **obj(
            {
                "version": {"const": "3.2"},
                "semantics": mapping(semantic),
                "resources": obj(
                    {"Architecture": local, "View": local}, "Architecture View"
                ),
                "elements": group_map,
                "connectors": obj({"connector": mapping(pair(2, 2))}, "connector"),
                "relationships": mapping(mapping(pair(3, 4)), groups),
                "attributes": mapping(attr, r"^[a-z][A-Za-z]+$"),
                "endpoints": mapping(pair(2, 2), identifier["pattern"]),
                "templates": obj(
                    {
                        "owners": mapping(text, groups),
                        "properties": mapping(bag),
                        "metadata": obj(catalog_metadata(), "tags"),
                        "system": text,
                        "lifecycle": text,
                    },
                    "owners properties metadata system lifecycle",
                ),
            },
            "version elements connectors relationships attributes endpoints templates semantics resources",
        ),
    }


def model(c):
    common = {
        "id": identifier,
        "name": text,
        "description": {"type": "string"},
        "properties": bag,
        "metadata": obj({**catalog_metadata(), **ownership()}),
    }
    groups = {**c["elements"], **c["connectors"]}
    rels = {k: v for group in c["relationships"].values() for k, v in group.items()}
    element = obj(
        {
            **common,
            "group": {"enum": list(groups)},
            "type": {"enum": [k for g in groups.values() for k in g]},
        },
        "id group type",
    )
    element["allOf"] = []
    for group, types in groups.items():
        then = {"properties": {"type": {"enum": list(types)}}}
        if group in c["elements"]:
            then["required"] = ["name"]
        element["allOf"].append(
            {"if": {"properties": {"group": {"const": group}}}, "then": then}
        )
    attrs = {}
    guards = []
    for field, spec in c["attributes"].items():
        attrs[field] = {
            "description": spec["description"],
            **(
                {"enum": spec["enum"]}
                if "enum" in spec
                else {"type": "boolean"}
                if isinstance(spec["example"], bool)
                else text
            ),
        }
        guards.append(
            {
                "if": {"required": [field]},
                "then": {
                    "properties": {
                        "type": {
                            "title": field,
                            "enum": [k for k, v in rels.items() if field in v[3:]],
                        }
                    }
                },
            }
        )
    rel = obj(
        {
            **common,
            "type": {"enum": list(rels)},
            "source": identifier,
            "target": identifier,
            **attrs,
        },
        "id type source target",
    )
    rel["allOf"] = guards
    xy = {"x": number, "y": number}
    presentation = {"ref": identifier, "style": bag}
    node = obj(
        {
            **presentation,
            "bounds": obj(
                {**xy, "width": positive, "height": positive}, "x y width height"
            ),
        },
        "ref",
    )
    edge = obj({**presentation, "bendpoints": array(obj(xy, "x y"))}, "ref")
    view = obj(
        {
            **common,
            "viewpoint": text,
            "direction": {"enum": ["TB", "BT", "LR", "RL"]},
            "style": bag,
            "nodes": array(node),
            "edges": array(edge),
        },
        "id name nodes edges",
    )
    return {
        "$schema": DRAFT,
        **obj(
            {
                "format": {"const": "architecture/v1"},
                "archimate": {"const": c["version"]},
                "model": obj(common, "id name"),
                "elements": array(element),
                "relationships": array(rel),
                "views": array(view),
            },
            "format archimate model elements relationships views",
        ),
    }


def resolved():
    props = {
        key: {"$ref": f"model.schema.json#/properties/{key}"}
        for key in ("format", "archimate", "model", "elements", "relationships")
    }
    props["view"] = {"$ref": "model.schema.json#/properties/views/items"}
    return {"$schema": DRAFT, **obj(props, " ".join(props))}


def kind_choices(c, names):
    index = build_index(c)
    options = []
    for name in names:
        info = index[name]
        options.append(
            {
                "const": name,
                "title": info["label"],
                "description": info["definition"] + " " + info["question"],
                "x-archiyaml-kind": info["uri"],
            }
        )
    return {"oneOf": options}


def project(c):
    """The on-disk project expands into the existing model interchange schema."""
    schema = model(c)
    props = schema["properties"]
    props["format"] = {"const": "architecture/v2"}
    props["elements"] = identifier
    nodes = props["views"]["items"]["properties"]["nodes"]
    node = nodes["items"]
    filename = {**identifier, "pattern": r"^[a-z][a-z0-9._-]*\.yaml$"}
    del node["properties"]["ref"]
    node["properties"]["file"] = filename
    node["required"] = ["file"]
    nodes["items"] = {"oneOf": [filename, node]}
    links = props["relationships"]
    links["items"] = either(links["items"], relationship_resource(c, links["items"]))
    view = props["views"]["items"]
    fields = {
        key: view["properties"][key]
        for key in ("nodes", "edges", "style", "direction", "viewpoint")
    }
    props["views"]["items"] = either(
        view, resource(kind_choices(c, ["View"]), obj(fields, "nodes edges"))
    )
    definitions = {}
    for key in ("relationships", "views"):
        definitions[key] = props[key]
        props[key] = {"$ref": f"#/$defs/{key}"}
    fields = {
        key: props[key] for key in ("archimate", "elements", "relationships", "views")
    }
    rich = resource(
        kind_choices(c, ["Architecture"]),
        obj(fields, "archimate elements relationships views"),
    )
    schema.pop("$schema")
    return {"$schema": DRAFT, "$defs": definitions, **either(schema, rich)}


def element(c):
    compact = model(c)["properties"]["elements"]["items"]
    types = compact["properties"]
    rich = resource(
        kind_choices(c, types["type"]["enum"]),
        obj({"group": types["group"]}, "group"),
        False,
    )
    rich["allOf"] = []
    for group, kinds in {**c["elements"], **c["connectors"]}.items():
        fields = {"spec": {"properties": {"group": {"const": group}}}}
        if group in c["elements"]:
            fields["metadata"] = {"required": ["title"]}
        rich["allOf"].append(
            {
                "if": {"properties": {"kind": {"enum": list(kinds)}}},
                "then": {"properties": fields},
            }
        )
    return {"$schema": DRAFT, **either(compact, rich)}


def catalog_metadata():
    labels = {
        "type": "object",
        "propertyNames": text,
        "additionalProperties": {"type": "string"},
    }
    return {
        "labels": labels,
        "annotations": labels,
        "tags": {**array(text), "uniqueItems": True},
        "links": array(
            obj(
                {
                    "title": text,
                    "url": {
                        "type": "string",
                        "pattern": r"^https?://[^/\s]+(?:/[^\s]*)?$",
                    },
                    "icon": text,
                },
                "title url",
            )
        ),
    }


def ownership():
    return {key: text for key in CATALOG_FIELDS}


def resource(kind, spec, title=True):
    metadata = obj(
        {
            "name": {
                **identifier,
                "description": "Stable ID matching the filename stem for elements.",
            },
            "title": text,
            "description": text,
            **catalog_metadata(),
        },
        "name title" if title else "name",
    )
    spec["properties"].update(ownership(), properties=bag)
    return obj(
        {
            "apiVersion": {"const": API_VERSION},
            "kind": kind,
            "metadata": metadata,
            "spec": spec,
        },
        "apiVersion kind metadata spec",
    )


def either(compact, rich):
    return {
        "if": {"type": "object", "required": ["apiVersion"]},
        "then": rich,
        "else": compact,
    }


def relationship_snippet(c):
    compact = model(c)["properties"]["relationships"]["items"]
    return {"$schema": DRAFT, **array(relationship_resource(c, compact))}


def relationship_resource(c, compact):
    attrs = {key: compact["properties"][key] for key in c["attributes"]}
    schema = resource(
        kind_choices(c, compact["properties"]["type"]["enum"]),
        obj({"source": identifier, "target": identifier, **attrs}, "source target"),
        False,
    )
    schema["allOf"] = []
    for group in c["relationships"].values():
        for kind, entry in group.items():
            disallowed = {field: False for field in attrs if field not in entry[3:]}
            schema["allOf"].append(
                {
                    "if": {"properties": {"kind": {"const": kind}}},
                    "then": {"properties": {"spec": {"properties": disallowed}}},
                }
            )
    return schema
