"""Reconcile an AWS EC2 describe-instances inventory with an existing model."""

import json
import re
import subprocess
from copy import deepcopy


def inventory(path):
    if path:
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(
        subprocess.check_output(
            ["aws", "ec2", "describe-instances", "--output", "json", "--no-cli-pager"],
            timeout=60,
        )
    )


def reconcile(model, data):
    if not isinstance(data, dict) or not isinstance(data.get("Reservations"), list):
        raise TypeError("Expected EC2 describe-instances JSON")
    result = deepcopy(model)
    used = {model["model"]["id"]} | {
        item["id"]
        for section in ("elements", "relationships", "views")
        for item in model[section]
    }
    known = {}
    for element in result["elements"]:
        key = element.get("properties", {}).get("aws.instanceId")
        if key is None:
            continue
        if not isinstance(key, str) or key in known:
            raise ValueError("Use one unique aws.instanceId string per mapped element")
        known[key] = element
    changes = []
    for group in data["Reservations"]:
        for instance in group["Instances"]:
            key = instance["InstanceId"]
            if not re.fullmatch("i-[a-f0-9]+", key):
                raise ValueError("Invalid EC2 instance identifier")
            record = known.get(key)
            if not record:
                ident = "ec2-" + key
                if ident in used:
                    raise ValueError(
                        f"ID collision: {ident}. Map aws.instanceId explicitly."
                    )
                used.add(ident)
                name = next(
                    (
                        t["Value"]
                        for t in instance.get("Tags", [])
                        if t["Key"] == "Name"
                    ),
                    key,
                )
                record = {
                    "id": ident,
                    "type": "Node",
                    "group": "technology",
                    "name": name or key,
                    "properties": {"aws.instanceId": key},
                }
                result["elements"].append(record)
                known[key] = record
                changes.append({"add": ident})
            for prop, value in (
                ("aws.state", instance.get("State", {}).get("Name")),
                ("aws.instanceType", instance.get("InstanceType")),
            ):
                props = record["properties"]
                if value and props.get(prop) != value:
                    changes.append(
                        {
                            "id": record["id"],
                            "field": prop,
                            "before": props.get(prop),
                            "after": value,
                        }
                    )
                    props[prop] = value
    return result, changes
