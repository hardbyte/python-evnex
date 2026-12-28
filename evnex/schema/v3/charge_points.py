from datetime import datetime
from typing import Any

from pydantic import Field

from evnex.schema.base import EvnexModel
from evnex.schema.v3.cost import (
    EvnexChargingConfiguration,
    EvnexElectricityCost,
    EvnexElectricityCostTotal,
    EvnexSessionCost,
    EvnexSessionEnergyUsage,
)
from evnex.schema.v3.relationships import EvnexRelationships


class EvnexEnergyTransaction(EvnexModel):
    meterStart: float
    startDate: datetime
    meterStop: float | None = None
    endDate: datetime | None = None
    reason: str | None = None


class EvnexEnergyUsage(EvnexModel):
    total: float
    distributionByTariff: Any = None
    distributionByEnergySource: Any = None


class EvnexChargeSchedulePeriod(EvnexModel):
    limit: float
    startPeriod: float


class EvnexChargeSchedule(EvnexModel):
    enabled: bool
    chargingSchedulePeriods: list[EvnexChargeSchedulePeriod]


class EvnexChargeProfile(EvnexModel):
    chargeSchedule: EvnexChargeSchedule | None = None


class EvnexChargePointFeature(EvnexModel):
    unlocked: bool


class EvnexChargePointFeatures(EvnexModel):
    PowerSensor: EvnexChargePointFeature
    Solar: EvnexChargePointFeature
    VehicleIntegration: EvnexChargePointFeature


class EvnexChargePointConnectorMeter(EvnexModel):
    currentL1: float | None = None
    currentL2: float | None = None
    currentL3: float | None = None
    frequency: float
    power: float
    raw_register: float = Field(..., alias="register")
    # Grid draw measured by the CT clamp; only present when a power sensor
    # is installed (features.PowerSensor.unlocked)
    supplyActivePower: float | None = None
    updatedDate: datetime
    temperature: float | None = None
    voltageL1N: float | None = None
    voltageL2N: float | None = None
    voltageL3N: float | None = None


class EvnexChargePointConnector(EvnexModel):
    evseId: str
    connectorFormat: str  # CABLE
    connectorType: str
    ocppStatus: str
    powerType: str  # AC_1_PHASE
    connectorId: str
    ocppCode: str  # CHARGING
    updatedDate: datetime
    meter: EvnexChargePointConnectorMeter | None = None
    maxVoltage: float
    maxAmperage: float


class EvnexChargePointConnectionConfiguration(EvnexModel):
    automaticallyManaged: bool
    preferredConnectionType: str  # Cell
    updatedDate: datetime
    wifiConnected: bool


class EvnexChargePointDetail(EvnexModel):
    connectors: list[EvnexChargePointConnector]
    createdDate: datetime
    electricityCost: EvnexElectricityCost
    firmware: str
    maxCurrent: float
    model: str
    name: str
    networkStatus: str
    networkStatusUpdatedDate: datetime
    ocppChargePointId: str
    profiles: EvnexChargeProfile
    serial: str
    timeZone: str
    tokenRequired: bool
    updatedDate: datetime
    vendor: str
    connectionConfiguration: EvnexChargePointConnectionConfiguration | None = None
    features: EvnexChargePointFeatures | None = None
    iccid: str | None = None
    isSolarEnabled: bool | None = None


class EvnexChargePointSessionAttributes(EvnexModel):
    totalCarbonUsage: float | None = None
    chargingStarted: datetime | None = None
    chargingStopped: datetime | None = None
    connectorId: str | None = None
    createdDate: datetime | None = None
    evseId: str | None = None
    sessionStatus: str | None = None
    startDate: datetime | None = None
    updatedDate: datetime | None = None
    authorizationMethod: str | None = None
    electricityCost: EvnexElectricityCost | None = None
    endDate: datetime | None = None
    totalChargingTime: float | None = None
    totalDuration: float | None = None
    totalEnergyUsage: EvnexEnergyUsage | None = None
    # Legacy: grid energy only, at a single flat rate. Prefer cost.
    totalCost: EvnexElectricityCostTotal | None = None
    totalPowerUsage: float | None = None
    # Cost and energy split over all tariffs (grid and solar), as shown in the
    # Evnex app; absent on older sessions
    cost: EvnexSessionCost | None = None
    energyUsage: EvnexSessionEnergyUsage | None = None
    chargingConfiguration: EvnexChargingConfiguration | None = None
    transaction: EvnexEnergyTransaction | None = None


class EvnexChargePointSession(EvnexModel):
    attributes: EvnexChargePointSessionAttributes
    id: str
    type: str
    relationships: EvnexRelationships | None = None


class EvnexGetChargePointSessionsResponse(EvnexModel):
    data: list[EvnexChargePointSession]
