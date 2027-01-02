import logging
import os
from abc import ABC, abstractmethod
from pathlib import Path

from . import utils

logger = logging.getLogger(__name__)


class BaseHandler[T](ABC):
    REPO_ROOT = Path(__file__).resolve().parent.parent
    NIX_CMD = ("nix", "--extra-experimental-features", "nix-command flakes")

    @property
    @abstractmethod
    def flake(self) -> Path: ...

    @abstractmethod
    def validate(self) -> None: ...

    @abstractmethod
    def get_inputs(self) -> T: ...

    @property
    def current_user(self) -> str:
        user = utils.get_current_user()
        return os.environ.get("SUDO_USER", user) if utils.is_root() else user

    @property
    def non_root_prefix(self) -> tuple[str, ...]:
        if not utils.is_root():
            return ()

        return "sudo", "-H", "-u", self.current_user

    def upgrade(self) -> None:
        cmd = (
            *self.non_root_prefix,
            *self.NIX_CMD,
            "flake",
            "update",
            "--flake",
            str(self.flake),
        )
        utils.run(cmd, echo=True)

    @property
    @abstractmethod
    def command(self) -> tuple[str, ...]: ...

    @abstractmethod
    def load_env(self, inputs: T) -> dict[str, str]: ...

    def execute(self, inputs: T) -> None:
        env = os.environ | self.load_env(inputs)
        utils.run(self.command, env=env, echo=True)

    def post_install(self, _inputs: T, /) -> None:
        logger.info("Done")

    def __call__(self, upgrade: bool) -> None:
        self.validate()

        inputs = self.get_inputs()

        if upgrade:
            self.upgrade()

        self.execute(inputs)
        self.post_install(inputs)
