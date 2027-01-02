import logging
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .utils import SetupError

if TYPE_CHECKING:
    from collections.abc import Iterable

logger = logging.getLogger(__name__)


def ask(
    label: str,
    default: str | None,
    pattern: str | None = None,
    unacceptable: Iterable[str] | None = None,
) -> str:
    unacceptable = unacceptable or set()

    while True:
        value = input(f"{label} [{default or ''}]: ").strip() or default

        if value is None:
            logger.error("Must supply a value for %s", label.lower())
            continue

        if pattern and re.fullmatch(pattern, value) is None:
            logger.error("Invalid %s: %s", label.lower(), value)
            continue

        if value in unacceptable:
            logger.error("Invalid %s: %s", label.lower(), value)
            continue

        return value


def confirm(question: str) -> bool:
    return input(f"{question} [y/N]: ").strip().lower() in ("y", "yes")


@dataclass(frozen=True)
class Input:
    label: str
    current: str | None
    target: str

    @property
    def changed(self) -> bool:
        return self.target != self.current

    def confirmed(self) -> Input:
        if self.current is None:
            return self

        if not self.changed:
            return self

        if not confirm(
            f"Change {self.label.lower()} from {self.current} to {self.target}?"
        ):
            raise SetupError("Cancelled by user")

        return self
