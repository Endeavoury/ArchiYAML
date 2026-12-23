"""Apply the operator's policy file without accepting client filesystem paths."""

import os

from werkzeug.exceptions import ServiceUnavailable

from archiyaml.io import load
from archiyaml.quality import quality


def report(model, warnings):
    path = os.getenv("ARCHIYAML_POLICY")
    try:
        return quality(model, warnings, load(path) if path else None)
    except (ValueError, OSError) as exc:
        raise ServiceUnavailable("Check the configured architecture policy.") from exc
