"""Write a new file-based ArchiYAML project from a validated v1 model."""

import argparse
import sys
from pathlib import Path

from archiyaml.io import parse_yaml
from archiyaml.scaffold import create


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New project directory")
    parser.add_argument("--strict", action="store_true", help="Reject unchecked rules")
    args = parser.parse_args()
    try:
        print(
            create(
                parse_yaml(sys.stdin.buffer.read(), "stdin"), args.output, args.strict
            )
        )
    except (OSError, ValueError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
