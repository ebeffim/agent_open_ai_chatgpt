from dataclasses import dataclass, field
from typing import Any


@dataclass
class AirlineContext:
    # Context is passed to SDK tools through RunContextWrapper.
    # These collections are intentionally in-memory for this exercise.
    bookings: dict[str, dict[str, Any]] = field(default_factory=dict)
    last_search_results: list[dict[str, Any]] = field(default_factory=list)
