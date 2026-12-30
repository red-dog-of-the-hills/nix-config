import shutil
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import override

from .base import Setup, SetupError, run
from .inputs import Param, ask


@dataclass(frozen=True)
class UserParams:
    user: Param
    email: Param


def get_git_config(key: str) -> str | None:
    cmd = "git", "config", "--get", key
    return run(cmd, output=True)


class UserSetup(Setup):
    @override
    def validate(self) -> None:
        if self.is_root():
            raise SetupError("Error: run --user without sudo")

        if shutil.which("nix") is None:
            raise SetupError("Error: install Nix first")

    @property
    @override
    def flake(self) -> Path:
        return self.REPO_ROOT / "user"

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

    def get_user(self) -> Param:
        current = get_git_config("user.name")
        target = ask(
            "Git User",
            current,
        )

        return Param(label="Git User", current=current, target=target).confirmed()

    def get_email(self) -> Param:
        current = get_git_config("user.email")
        target = ask("Git Email", current)

        return Param(label="Git Email", current=current, target=target).confirmed()

    @cached_property
    def params(self) -> UserParams:
        return UserParams(user=self.get_user(), email=self.get_email())

    @property
    @override
    def env(self) -> dict[str, str]:
        return {
            "NIX_USERNAME": self.current_user,
            "NIX_HOME_DIRECTORY": str(Path.home()),
            "GIT_USER": self.params.user.target,
            "GIT_EMAIL": self.params.email.target,
        }
