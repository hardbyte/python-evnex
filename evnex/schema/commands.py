from evnex.schema.base import EvnexModel


class EvnexCommandResponse(EvnexModel):
    message: str
    status: str  # Accepted
