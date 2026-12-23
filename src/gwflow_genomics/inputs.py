import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class _RetainedOutput(Protocol):
    """Describe a named Task output without importing gwflow's internal classes."""

    @property
    def task_name(self) -> str: ...

    @property
    def name(self) -> str: ...


type _File = str | Path | _RetainedOutput


def _validate_sample_name(sample_name: str) -> None:
    if not isinstance(sample_name, str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._-]*", sample_name
    ):
        raise ValueError(
            "sample_name must start with an ASCII letter or digit and contain only "
            "ASCII letters, digits, periods, underscores, and hyphens"
        )


@dataclass(frozen=True)
class CramSample:
    """One named CRAM and its explicit CRAI, as paths or upstream Task outputs."""

    sample_name: str
    cram: _File
    crai: _File

    def __post_init__(self) -> None:
        _validate_sample_name(self.sample_name)


@dataclass(frozen=True)
class BamSample:
    """One named BAM and its explicit BAI, as paths or upstream Task outputs."""

    sample_name: str
    bam: _File
    bai: _File

    def __post_init__(self) -> None:
        _validate_sample_name(self.sample_name)
