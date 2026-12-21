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
                "elements": group_map,
                "connectors": obj({"connector": mapping(pair(2, 2))}, "connector"),
                "relationships": mapping(mapping(pair(3, 4)), groups),
                "attributes": mapping(attr, r"^[a-z][A-Za-z]+$"),
                "endpoints": mapping(pair(2, 2), identifier["pattern"]),
            },
            "version elements connectors relationships attributes endpoints",
        ),
    }


def model(c):
    common = {
        "id": identifier,
        "name": text,
        "description": {"type": "string"},
        "properties": bag,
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
    return schema


def element(c):
    return {"$schema": DRAFT, **model(c)["properties"]["elements"]["items"]}
