from dataclasses import dataclass, field
from typing import Any


@dataclass
class AirlineContext:
    # Context is passed to SDK tools through RunContextWrapper and is never
    # sent to the model. Durable data lives in repository.py.

    # Stands in for the authenticated user; tools use it for authorization.
    user_id: str
    # Set by the propose_booking tool; main.py asks the user to confirm it.
    pending_booking: dict[str, Any] | None = None
    last_search_results: list[dict[str, Any]] = field(default_factory=list)
