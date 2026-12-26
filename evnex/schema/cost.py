from evnex.schema.base import EvnexModel


class EvnexCost(EvnexModel):
    currency: str | None = None
    cost: float | None = None
