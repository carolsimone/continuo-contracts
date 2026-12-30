"""Read the memory and the CPU that a node's contract asks for its Jobs.

A contract writes them in the `continuo` properties `memory` and `cpu`. The two functions here are
the one definition of what those values may be: the validation of a contract calls them to check a
value, and continuo calls them to get the number it runs the node with, so the two always agree.
"""

import re

from decimal import Decimal
from typing import Final

from continuo_contracts.errors import JobSizeError

_MEBIBYTE: Final = 2**20
_MEMORY_UNITS: Final = {"Mi": _MEBIBYTE, "Gi": 2**10 * _MEBIBYTE}
_MEMORY_MIN: Final = 64 * _MEBIBYTE
_MEMORY_MAX: Final = 2**20 * _MEBIBYTE

_CPU_MIN: Final = 50
_CPU_MAX: Final = 64_000

# Each pattern bounds how many digits a value has, so no text makes a number of any length.
_MEMORY: Final = re.compile(r"([0-9]{1,7})(Mi|Gi)")
_CORES: Final = re.compile(r"[0-9]{1,2}(\.[0-9]{1,3})?")
_MILLICORES: Final = re.compile(r"([0-9]{1,5})m")


def memory_bytes(value: object) -> int:
    """Return the bytes of the `memory` of a contract, such as `8Gi`.

    Only a string of a whole number and `Mi` or `Gi`, from `64Mi` to 1Ti (`1024Gi`), is read. Any
    other value raises `JobSizeError`.

    >>> memory_bytes("8Gi")
    8589934592
    """
    if isinstance(value, str) and (match := _MEMORY.fullmatch(value)):
        size = int(match[1]) * _MEMORY_UNITS[match[2]]
        if _MEMORY_MIN <= size <= _MEMORY_MAX:
            return size
    raise JobSizeError(
        "must be a whole number of Mi or Gi from 64Mi to 1Ti (1024Gi), such as 8Gi"
    )


def cpu_millicores(value: object) -> int:
    """Return the thousandths of a core of the `cpu` of a contract, such as `2`, `0.5` or `500m`.

    A number of cores, written as a number or as a string, has at most three decimals. Only a
    value from `50m` to 64 cores is read. Any other value, a boolean too, raises `JobSizeError`.

    >>> cpu_millicores(0.5)
    500
    >>> cpu_millicores("500m")
    500
    """
    size = _millicores(value)
    if size is not None and _CPU_MIN <= size <= _CPU_MAX:
        return size
    raise JobSizeError(
        "must be a number of cores with at most three decimals, or thousandths of a core such as "
        "500m, from 50m to 64 cores"
    )


def _millicores(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value * 1000
    # The shortest text of a float is the number its author wrote, so 0.29 is 290 and not 289.
    text = repr(value) if isinstance(value, float) else value
    if not isinstance(text, str):
        return None
    if match := _MILLICORES.fullmatch(text):
        return int(match[1])
    return int(Decimal(text) * 1000) if _CORES.fullmatch(text) else None
