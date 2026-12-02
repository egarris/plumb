"""Entry point for the `plumb` command. Subcommands register here as later cards add them."""

from __future__ import annotations

import argparse
import os
from collections.abc import Sequence
from importlib.metadata import version

DISTRIBUTION = "plumb-agent"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="plumb",
        description="Plumb: an incident investigation agent for the OpenTelemetry demo.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {version(DISTRIBUTION)}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
