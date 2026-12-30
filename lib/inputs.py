import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from .base import SetupError

if TYPE_CHECKING:
    from collections.abc import Iterable


def ask(
    label: str,
    default: str | None,
    pattern: str | None = None,
    unacceptable: Iterable[str] | None = None,
) -> str:
    unacceptable = unacceptable or set()

    while True:
        value = input(f"{label} [{default}]: ").strip() or default

        if value is None:
            print(f"Invalid {label.lower()}: {value}")
            continue

        if pattern and re.fullmatch(pattern, value) is None:
            print(f"Invalid {label.lower()}: {value}")
            continue

        if value in unacceptable:
            print(f"Invalid {label.lower()}: {value}")
            continue

        return value


def confirm(question: str) -> bool:
    return input(f"{question} [y/N]: ").strip().lower() in ("y", "yes")


@dataclass(frozen=True)
class Param:
    label: str
    current: str | None
    target: str

    @property
    def changed(self) -> bool:
        return self.target != self.current

    def confirmed(self) -> Self:
        if self.changed and not confirm(
            f"Change the {self.label.lower()} from {self.current} to {self.target}?"
        ):
            raise SetupError("Error: cancelled by user")

        return self
