import os
import pwd
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence


class SetupError(Exception):
    pass


def run(
    command: Sequence[str], env: dict[str, str] | None = None, output: bool = False
) -> str | None:
    try:
        result = subprocess.run(
            command, env=env, check=True, capture_output=output, text=output
        )
    except OSError as e:
        raise SetupError(f"Error: could not run {command[0]}: {e.strerror}") from e
    except subprocess.CalledProcessError as e:
        raise SetupError(
            f"Error: {' '.join(command)} failed with exit code {e.returncode}"
        ) from e

    return result.stdout.strip() or None if output else None


class Setup(ABC):
    REPO_ROOT = Path(__file__).resolve().parent.parent
    NIX_CMD = ("nix", "--extra-experimental-features", "nix-command flakes")

    @staticmethod
    def is_nix_os() -> bool:
        return Path("/etc/NIXOS").exists()

    @staticmethod
    def is_root() -> bool:
        return os.geteuid() == 0

    @property
    def current_user(self) -> str:
        user = pwd.getpwuid(os.getuid()).pw_name

        match self.is_root():
            case True:
                return os.environ.get("SUDO_USER", user)
            case False:
                return user

    @abstractmethod
    def validate(self) -> None: ...

    @property
    def prefix(self) -> tuple[str, ...]:
        return ()

    @property
    @abstractmethod
    def flake(self) -> Path: ...

    def upgrade(self) -> None:
        cmd = *self.prefix, *self.NIX_CMD, "flake", "update", "--flake", str(self.flake)
        run(cmd)

    @property
    @abstractmethod
    def command(self) -> tuple[str, ...]: ...

    @property
    @abstractmethod
    def env(self) -> dict[str, str]: ...

    def execute(self) -> None:
        run(self.command, env=os.environ | self.env)

    def post_install(self) -> None:
        print("Done.")

    def __call__(self, upgrade: bool) -> None:
        self.validate()

        if upgrade:
            self.upgrade()

        self.execute()
        self.post_install()
