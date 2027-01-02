import logging
import os
import pwd
import shutil
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

logger = logging.getLogger(__name__)


class SetupError(Exception):
    pass


def run(
    command: Sequence[str],
    env: dict[str, str] | None = None,
    output: bool = False,
    echo: bool = False,
) -> str | None:
    cmd_str = " ".join(command)
    if echo:
        logger.info("CMD: %s", cmd_str)

    try:
        result = subprocess.run(
            command, env=env, check=True, capture_output=output, text=output
        )
    except OSError as e:
        raise SetupError(f"Error: could not run {command[0]}: {e.strerror}") from e
    except subprocess.CalledProcessError as e:
        raise SetupError(
            f"Error: {cmd_str} failed with exit code {e.returncode}"
        ) from e

    if output:
        return result.stdout.strip() or None


def is_installed(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def is_nix_os() -> bool:
    return Path("/etc/NIXOS").exists()


def is_root() -> bool:
    return os.geteuid() == 0


def get_current_user() -> str:
    return pwd.getpwuid(os.getuid()).pw_name
