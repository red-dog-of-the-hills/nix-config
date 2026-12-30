import os
import socket
from dataclasses import dataclass
from functools import cached_property
from typing import TYPE_CHECKING, ClassVar, override

from .base import Setup, SetupError
from .inputs import Param, ask

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class SystemParams:
    user: Param
    host: Param


class SystemSetup(Setup):
    DEFAULT_DISTRO = "<distro-name>"

    USERNAME_PATTERN = r"[a-z_][a-z0-9_-]*"
    HOSTNAME_PATTERN = r"[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?"

    INVALID_USERNAMES: ClassVar[set[str]] = {"root"}

    @override
    def validate(self) -> None:
        if not self.is_nix_os():
            raise SetupError("Error: can only bootstrap a NixOS installation")

        if not self.is_root():
            raise SetupError("Error: run with sudo")

        if self.current_user in self.INVALID_USERNAMES:
            raise SetupError("Error: run with sudo from a normal user account")

    @property
    @override
    def prefix(self) -> tuple[str, ...]:
        return ("sudo", "-H", "-u", self.current_user)

    @property
    @override
    def flake(self) -> Path:
        return self.REPO_ROOT / "system"

    @property
    @override
    def command(self) -> tuple[str, ...]:
        return (
            "nixos-rebuild",
            "boot",
            "--impure",
            "--flake",
            f"{self.flake}#wsl",
        )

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

    @cached_property
    def params(self) -> SystemParams:
        return SystemParams(user=self.get_user(), host=self.get_host())

    @property
    @override
    def env(self) -> dict[str, str]:
        return {
            "NIX_USERNAME": self.params.user.target,
            "NIX_HOSTNAME": self.params.host.target,
        }

    @override
    def post_install(self) -> None:
        distro = os.environ.get("WSL_DISTRO_NAME", self.DEFAULT_DISTRO)

        print("Done. Now exit, and run these in PowerShell:")
        print(f"  wsl -t {distro}")

        if self.params.user.changed:
            print(f"  wsl -d {distro} --user root exit")
            print(f"  wsl -t {distro}")

        print(f"  wsl -d {distro}")
