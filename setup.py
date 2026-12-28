#!/usr/bin/env python3

import argparse
import os
import pwd
import re
import shutil
import socket
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, Self

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parent

NIX = ("nix", "--extra-experimental-features", "nix-command flakes")


class BootstrapError(Exception):
    pass


@dataclass(frozen=True)
class Args:
    system: bool
    upgrade: bool


@dataclass(frozen=True)
class Param:
    label: str
    current: str
    target: str

    @property
    def changed(self) -> bool:
        return self.target != self.current

    def confirmed(self) -> Self:
        if self.changed and not confirm(
            f"Change the {self.label.lower()} from {self.current} to {self.target}?"
        ):
            raise BootstrapError("Error: cancelled by user")

        return self


@dataclass(frozen=True)
class SystemParams:
    user: Param
    host: Param


def ask(
    label: str,
    default: str,
    pattern: str | None = None,
    unacceptable: Iterable[str] | None = None,
) -> str:
    unacceptable = unacceptable or set()

    while True:
        value = input(f"{label} [{default}]: ").strip() or default

        if pattern and re.fullmatch(pattern, value) is None:
            print(f"Invalid {label.lower()}: {value}")
            continue

        if value in unacceptable:
            print(f"Invalid {label.lower()}: {value}")
            continue

        return value


def confirm(question: str) -> bool:
    return input(f"{question} [y/N]: ").strip().lower() in ("y", "yes")


def run(command: Sequence[str], env: dict[str, str] | None = None) -> None:
    try:
        subprocess.run(command, env=env, check=True)
    except OSError as e:
        raise BootstrapError(f"Error: could not run {command[0]}: {e.strerror}") from e
    except subprocess.CalledProcessError as e:
        raise BootstrapError(
            f"Error: {' '.join(command)} failed with exit code {e.returncode}"
        ) from e


def upgrade_versions(prefix: Sequence[str] = ()) -> None:
    run([*prefix, *NIX, "flake", "update", "--flake", str(REPO_ROOT)])


class SystemSetup:
    DEFAULT_DISTRO = "<distro-name>"

    USERNAME_PATTERN = r"[a-z_][a-z0-9_-]*"
    HOSTNAME_PATTERN = r"[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?"

    INVALID_USERNAMES: ClassVar[set[str]] = {"root"}

    @staticmethod
    def is_nix_os() -> bool:
        return Path("/etc/NIXOS").exists()

    @staticmethod
    def is_root() -> bool:
        return os.geteuid() == 0

    @classmethod
    def validate(cls) -> None:
        if not cls.is_nix_os():
            raise BootstrapError("Error: can only bootstrap a NixOS installation")

        if not cls.is_root():
            raise BootstrapError("Error: run with sudo")

        if os.environ.get("SUDO_USER") in cls.INVALID_USERNAMES:
            raise BootstrapError("Error: run with sudo from a normal user account")

    @property
    def current_user(self) -> str:
        current = os.environ.get("SUDO_USER")
        if current is None:
            raise BootstrapError("Error: run with sudo from a normal user account")

        return current

    def get_user(self) -> Param:
        current = self.current_user
        target = ask(
            "Username",
            current,
            pattern=self.USERNAME_PATTERN,
            unacceptable=self.INVALID_USERNAMES,
        )

        return Param(label="User", current=current, target=target).confirmed()

    def get_host(self) -> Param:
        current = socket.gethostname()
        target = ask("Hostname", current, pattern=self.HOSTNAME_PATTERN)

        return Param(label="Host", current=current, target=target).confirmed()

    def get_params(self) -> SystemParams:
        return SystemParams(user=self.get_user(), host=self.get_host())

    def upgrade(self) -> None:
        # As the invoking user, so flake.lock doesn't become root-owned.
        prefix = ("sudo", "-H", "-u", self.current_user)

        run([*prefix, *NIX, "flake", "update", "--flake", str(REPO_ROOT / "system")])

    def rebuild(self, params: SystemParams) -> None:
        env = os.environ | {
            "NIX_USERNAME": params.user.target,
            "NIX_HOSTNAME": params.host.target,
        }

        run(
            [
                "nixos-rebuild",
                "boot",
                "--impure",
                "--flake",
                f"{REPO_ROOT / "system"}#wsl",
            ],
            env=env,
        )

    def post_install(self, logout: bool) -> None:
        distro = os.environ.get("WSL_DISTRO_NAME", self.DEFAULT_DISTRO)

        print("Done. Now exit, and run these in PowerShell:")
        print(f"  wsl -t {distro}")

        if logout:
            print(f"  wsl -d {distro} --user root exit")
            print(f"  wsl -t {distro}")

        print(f"  wsl -d {distro}")

    def run(self, upgrade: bool) -> None:
        self.validate()

        params = self.get_params()
        user_changed = params.user.changed

        if upgrade:
            self.upgrade()

        self.rebuild(params)
        self.post_install(logout=user_changed)


class UserSetup:
    @staticmethod
    def validate() -> None:
        if os.geteuid() == 0:
            raise BootstrapError("Error: run --user without sudo")

        if shutil.which("nix") is None:
            raise BootstrapError("Error: install Nix first")

    def upgrade(self) -> None:
        run([*NIX, "flake", "update", "--flake", str(REPO_ROOT / "user")])

    def switch(self) -> None:
        env = os.environ | {
            "NIX_USERNAME": pwd.getpwuid(os.getuid()).pw_name,
            "NIX_HOME_DIRECTORY": str(Path.home()),
        }

        run(
            [
                *NIX,
                "run",
                f"{REPO_ROOT / "user"}#home-manager",
                "--",
                "switch",
                "--extra-experimental-features",
                "nix-command flakes",
                "--impure",
                "-b",
                "bak",
                "--flake",
                f"{REPO_ROOT / "user"}#default",
            ],
            env=env,
        )

    def run(self, upgrade: bool) -> None:
        self.validate()

        if upgrade:
            upgrade_versions()

        self.switch()


def parse_args() -> Args:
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
    return Args(system=args.system, upgrade=args.upgrade)


def main() -> None:
    args = parse_args()

    handler = SystemSetup() if args.system else UserSetup()
    handler.run(upgrade=args.upgrade)


if __name__ == "__main__":
    try:
        main()
    except BootstrapError as e:
        sys.exit(str(e))
    except KeyboardInterrupt, EOFError:
        sys.exit("Cancelled")
