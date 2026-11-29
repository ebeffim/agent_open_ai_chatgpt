from dataclasses import dataclass


@dataclass
class AirlineContext:
    # Context is passed to SDK tools through RunContextWrapper and is never
    # sent to the model. Durable data lives in repository.py.

    # Stands in for the authenticated user; tools use it for authorization.
    user_id: str
