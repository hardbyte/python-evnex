from evnex.schema.base import EvnexModel


class EvnexCommandResponse(EvnexModel):
    message: str | None = None
    status: str  # Accepted
