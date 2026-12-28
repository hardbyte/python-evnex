from typing import Any

from pydantic import ConfigDict, Field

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


# One value that fails validation rejects the whole sessions response, so the
# details below are all optional.
class EvnexSessionCost(EvnexModel):
    """Session cost as shown in the Evnex app.

    Unlike the legacy ``totalCost``, which prices only the grid energy at a
    single flat rate, this covers every tariff of the session's charging
    configuration, e.g. grid energy at the import rate and solar energy at
    the export rate.
    """

    total: float | None = None
    distributionByTariff: dict[str, float | None] | None = (
        None  # % of the cost per tariff
    )


class EvnexSessionEnergyUsage(EvnexModel):
    total: float | None = None  # Wh
    distributionByTariff: dict[str, float | None] | None = (
        None  # % of the energy per tariff
    )


class EvnexTariffAmount(EvnexModel):
    amount: float | None = None  # per kWh
    type: str | None = None  # TIME_OF_USE


class EvnexChargingTariffs(EvnexModel):
    # Dumps use the field names, so accept those as well as the API's names
    model_config = ConfigDict(populate_by_name=True)

    # "import" is a Python keyword, hence the alias
    import_tariffs: dict[str, EvnexTariffAmount] | None = Field(
        default=None, alias="import"
    )
    export_tariffs: dict[str, EvnexTariffAmount] | None = Field(
        default=None, alias="export"
    )


class EvnexChargingConfiguration(EvnexModel):
    """Tariffs that applied to a session, as configured in the Evnex app."""

    currency: str | None = None
    tariffs: EvnexChargingTariffs | None = None
    periods: Any = None
    repeats: str | None = None
