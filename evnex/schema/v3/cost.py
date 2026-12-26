from typing import Any

from evnex.schema.base import EvnexModel


class EvnexElectricityTariff(EvnexModel):
    start: float
    rate: float
    type: str  # Flat


class EvnexElectricityCost(EvnexModel):
    currency: str  # NZD
    tariffs: list[EvnexElectricityTariff]
    tariffType: str
    cost: float | None = None


class EvnexElectricityCostTotal(EvnexModel):
    currency: str  # NZD
    amount: float
    distribution: Any = None
