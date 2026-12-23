"""Team policy evaluation is independent of ArchiMate validation."""

from . import list_types
from .analysis import orphans
from .diagnostics import diagnostics


def check_policy(model, policy):
    if (
        not isinstance(policy, dict)
        or policy.get("apiVersion") != "archiyaml/v1"
        or policy.get("kind") != "Policy"
        or not isinstance(policy.get("spec"), dict)
    ):
        raise ValueError("Expected an archiyaml/v1 Policy with spec.rules")
    rules = policy["spec"].get("rules")
    if not isinstance(rules, list) or not rules:
        raise ValueError("Provide a non-empty spec.rules array")
    catalog = list_types()
    kinds = {
        kind
        for family in ("elements", "relationships", "connectors")
        for group in catalog[family].values()
        for kind in group
    }
    findings = []
    seen = set()
    for i, rule in enumerate(rules):
        if (
            not isinstance(rule, dict)
            or set(rule) != {"id", "severity", "appliesTo", "required"}
            or not isinstance(rule["id"], str)
            or not rule["id"].strip()
            or rule["id"] in seen
            or rule["severity"] not in ("warning", "error")
            or not isinstance(rule["appliesTo"], str)
            or rule["appliesTo"] not in kinds
            or not isinstance(rule["required"], list)
            or not rule["required"]
            or not all(isinstance(k, str) and k.strip() for k in rule["required"])
        ):
            raise ValueError(
                f"Invalid policy rule {i}. Provide unique id, valid appliesTo, severity and required fields."
            )
        seen.add(rule["id"])
        for record in model["elements"] + model["relationships"]:
            if record["type"] != rule["appliesTo"]:
                continue
            for key in rule["required"]:
                value = record
                for field in (
                    ("metadata." + key)
                    if key in ("owner", "system", "lifecycle")
                    else key
                ).split("."):
                    value = value.get(field) if isinstance(value, dict) else None
                if (
                    value is None
                    or value in ("", [], {})
                    or (isinstance(value, str) and not value.strip())
                ):
                    findings.append(
                        {
                            "id": record["id"],
                            "rule": rule["id"],
                            "severity": rule["severity"],
                            "field": key,
                        }
                    )
    return findings


def quality(model, warnings, policy=None):
    findings = check_policy(model, policy) if policy is not None else []
    elements = model["elements"]
    return {
        "counts": {k: len(model[k]) for k in ("elements", "relationships", "views")},
        "missingOwner": [
            e["id"] for e in elements if not e.get("metadata", {}).get("owner")
        ],
        "missingDescription": [e["id"] for e in elements if not e.get("description")],
        "orphans": orphans(model),
        "unchecked": [
            d["id"]
            for d in diagnostics({"warnings": warnings, "errors": []})
            if d["code"] == "unchecked_relationship"
        ],
        "violations": findings,
    }
