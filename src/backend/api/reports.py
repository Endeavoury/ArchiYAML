"""Apply the operator's policy file without accepting client filesystem paths."""

import os

from werkzeug.exceptions import ServiceUnavailable

from archyaml.io import load
from archyaml.quality import quality


def report(model, warnings):
    path = os.getenv("ARCHYAML_POLICY")
    try:
        return quality(model, warnings, load(path) if path else None)
    except (ValueError, OSError) as exc:
        raise ServiceUnavailable("Check the configured architecture policy.") from exc
