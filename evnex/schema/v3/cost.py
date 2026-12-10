from typing import Any

from pydantic import BaseModel, Field


class EvnexElectricityTariff(BaseModel):
    start: float
    rate: float
    type: str  # Flat


class EvnexElectricityCost(BaseModel):
    currency: str  # NZD
    tariffs: list[EvnexElectricityTariff]
    tariffType: str
    cost: float | None = None


class EvnexElectricityCostTotal(BaseModel):
    currency: str  # NZD
    amount: float
    distribution: Any = None


class EvnexSessionCost(BaseModel):
    """Session cost as shown in the Evnex app.

    Unlike the legacy ``totalCost``, which prices only the grid energy at a
    single flat rate, this covers every tariff of the session's charging
    configuration, e.g. grid energy at the import rate and solar energy at
    the export rate.
    """

    total: float
    distributionByTariff: dict[str, float] | None = None  # % of the cost per tariff


class EvnexSessionEnergyUsage(BaseModel):
    total: float  # Wh
    distributionByTariff: dict[str, float] | None = None  # % of the energy per tariff


class EvnexTariffAmount(BaseModel):
    amount: float  # per kWh
    type: str | None = None  # TIME_OF_USE


class EvnexChargingTariffs(BaseModel):
    # "import" is a Python keyword, hence the alias
    import_tariffs: dict[str, EvnexTariffAmount] = Field(
        default_factory=dict, alias="import"
    )
    export_tariffs: dict[str, EvnexTariffAmount] = Field(
        default_factory=dict, alias="export"
    )


class EvnexChargingConfiguration(BaseModel):
    """Tariffs that applied to a session, as configured in the Evnex app."""

    currency: str | None = None
    tariffs: EvnexChargingTariffs | None = None
    periods: Any = None
    repeats: str | None = None
