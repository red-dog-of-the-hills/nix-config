#!/usr/bin/env python3

import argparse
import logging
import sys
from dataclasses import dataclass

from lib import SetupError, SystemHandler, UserHandler

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CLIArgs:
    system: bool
    upgrade: bool


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")


def parse_args() -> CLIArgs:
    parser = argparse.ArgumentParser(
        description="Bootstrap a NixOS installation or a user environment"
    )

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--system", action="store_true", help="Set up NixOS (requires sudo)"
    )
    mode.add_argument("--user", action="store_true", help="Set up the user environment")

    parser.add_argument(
        "--upgrade",
        action="store_true",
        help="Upgrade the versions of installed packages",
    )

    args = parser.parse_args()
    return CLIArgs(system=args.system, upgrade=args.upgrade)


def main() -> None:
    configure_logging()
    args = parse_args()

    handler = SystemHandler() if args.system else UserHandler()
    handler(upgrade=args.upgrade)


if __name__ == "__main__":
    try:
        main()
    except SetupError as e:
        sys.exit(f"[Error] {e}")
    except KeyboardInterrupt, EOFError:
        sys.exit("Cancelled")
