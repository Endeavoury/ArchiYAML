"""Structured counterparts of the human-readable validation messages."""

import re


def diagnostics(report, fallback="<memory>"):
    items = []
    for level in ("errors", "warnings"):
        for text in report[level]:
            match = re.match(
                r"^(.*?): (\$[^ :]*)(?: \(id=([^)]+)\))?: (.*)$", text, re.DOTALL
            )
            file, location, ident, message = (
                match.groups() if match else (str(fallback), "$", None, text)
            )
            code = "invalid_model"
            if message.startswith(("unchecked ", "forbidden ")):
                code = message.split()[0] + "_relationship"
            elif (
                "policy rule" in message
                or "archiyaml/v1 Policy" in message
                or "spec.rules array" in message
            ):
                code = "invalid_policy"
            elif location == "$.policy":
                code = "policy_violation"
            elif ".views[" in location:
                code = "invalid_view"
                if ".yaml" in message:
                    message += ". Restore the referenced file or update the view."
            elif "fix YAML" in message:
                code = "invalid_yaml"
            items.append(
                {
                    "code": code,
                    "severity": level[:-1],
                    "file": file,
                    "location": location,
                    "id": ident,
                    "message": message,
                }
            )
    return items
