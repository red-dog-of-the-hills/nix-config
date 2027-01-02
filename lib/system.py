import logging
import os
import socket
from dataclasses import dataclass
from typing import TYPE_CHECKING, override

from . import utils
from .handler import BaseHandler
from .inputs import Input, ask

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SystemParams:
    user: Input
    host: Input


class SystemHandler(BaseHandler[SystemParams]):
    DEFAULT_DISTRO = "<distro-name>"

    USERNAME_PATTERN = r"[a-z_][a-z0-9_-]*"
    HOSTNAME_PATTERN = r"[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?"

    ROOT = "root"

    @property
    @override
    def flake(self) -> Path:
        return self.REPO_ROOT / "system"

    @override
    def validate(self) -> None:
        if not utils.is_nix_os():
            raise utils.SetupError("Can only bootstrap a NixOS installation")

        if not utils.is_root() or self.current_user == self.ROOT:
            raise utils.SetupError("Run with sudo from a normal user account")

    def get_user(self) -> Input:
        current = self.current_user
        target = ask(
            "Username",
            current,
            pattern=self.USERNAME_PATTERN,
            unacceptable={self.ROOT},
        )

        return Input(label="User", current=current, target=target).confirmed()

    def get_host(self) -> Input:
        current = socket.gethostname()
        target = ask("Hostname", current, pattern=self.HOSTNAME_PATTERN)

        return Input(label="Host", current=current, target=target).confirmed()

    @override
    def get_inputs(self) -> SystemParams:
        return SystemParams(user=self.get_user(), host=self.get_host())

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

    @override
    def load_env(self, inputs: SystemParams) -> dict[str, str]:
        return {
            "NIX_USERNAME": inputs.user.target,
            "NIX_HOSTNAME": inputs.host.target,
        }

    @override
    def post_install(self, inputs: SystemParams) -> None:
        distro = os.environ.get("WSL_DISTRO_NAME", self.DEFAULT_DISTRO)

        logger.info("Done. Now exit, and run these in PowerShell:")
        logger.info("wsl -t %s", distro)

        if inputs.user.changed:
            logger.info("wsl -d %s --user root exit", distro)
            logger.info("wsl -t %s", distro)

        logger.info("wsl -d %s", distro)
