import logging
from dataclasses import dataclass
from pathlib import Path
from typing import override

from . import utils
from .git import get_config as get_git_config
from .handler import BaseHandler
from .inputs import Input, ask

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class UserParams:
    user: Input
    email: Input


class UserHandler(BaseHandler[UserParams]):
    PREREQUISITES = ("git", "nix")

    @property
    @override
    def flake(self) -> Path:
        return self.REPO_ROOT / "user"

    @override
    def validate(self) -> None:
        if utils.is_root():
            raise utils.SetupError("Run without sudo from a normal user account")

        for p in self.PREREQUISITES:
            if not utils.is_installed(p):
                raise utils.SetupError(f"Need {p} on PATH")

    def get_user(self) -> Input:
        current = get_git_config("user.name")
        target = ask(
            "Git User",
            current,
        )

        return Input(label="Git User", current=current, target=target).confirmed()

    def get_email(self) -> Input:
        current = get_git_config("user.email")
        target = ask("Git Email", current)

        return Input(label="Git Email", current=current, target=target).confirmed()

    @override
    def get_inputs(self) -> UserParams:
        return UserParams(user=self.get_user(), email=self.get_email())

    @property
    @override
    def command(self) -> tuple[str, ...]:
        return (
            *self.NIX_CMD,
            "run",
            f"{self.flake}#home-manager",
            "--",
            "switch",
            "--extra-experimental-features",
            "nix-command flakes",
            "--impure",
            "-b",
            "bak",
            "--flake",
            f"{self.flake}#default",
        )

    @override
    def load_env(self, inputs: UserParams) -> dict[str, str]:
        return {
            "NIX_USERNAME": self.current_user,
            "NIX_HOME_DIRECTORY": str(Path.home()),
            "GIT_USER": inputs.user.target,
            "GIT_EMAIL": inputs.email.target,
        }
