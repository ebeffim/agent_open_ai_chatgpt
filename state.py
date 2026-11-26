from dataclasses import dataclass, field
from typing import Any


@dataclass
class AirlineContext:
    # Context is passed to SDK tools through RunContextWrapper.
    # Per-process scratch state only; durable data lives in repository.py.
    last_search_results: list[dict[str, Any]] = field(default_factory=list)
