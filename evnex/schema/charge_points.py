from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import Field

from evnex.schema.base import EvnexModel
from evnex.schema.cost import EvnexCost


class ChargingLogic(StrEnum):
    UNAVAILABLE = "Unavailable"
    NOVEHICLE = "NoVehicle"
    VEHICLE = "Vehicle"
    TRANSFER = "Transfer"
    FAULT = "Fault"


class ChargingCurrentControl(StrEnum):
    FULLPOWER = "FullPower"
    THERMALLIMITED = "ThermalLimited"
    LLMLIMITED = "LLMLimited"
    WAITINGSCHEDULE = "WaitingSchedule"
    WAITINGSOLAR = "WaitingSolar"
    SOLARCONTROL = "SolarControl"
    SCHEDULELIMITED = "ScheduleLimited"
    SUPPLYLIMITED = "SupplyLimited"


class E2LEDState(StrEnum):
    OFF = "Off"
    IDLE = "Idle"
    CHARGING = "Charging"
    CHARGENOWCHARGING = "ChargeNowCharging"
    CHARGENOWNOTCHARGING = "ChargeNowNotCharging"
    FAULT = "Fault"
    DISABLED = "Disabled"
    WAITSCHEDULE = "WaitSchedule"
    WAITSOLAR = "WaitSolar"
    WAITVEHICLE = "WaitVehicle"
    SHUTTINGDOWN = "ShuttingDown"


class AntiSleepState(StrEnum):
    DISABLED = "Disabled"
    ENABLED = "Enabled"
    ACTIVE = "Active"
    NA = "NA"


class ChargePointStatus(EvnexModel):
    chargeNow: bool
    chargingLogic: ChargingLogic
    chargingCurrentControl: ChargingCurrentControl
    LEDState: E2LEDState
    AntiSleep: AntiSleepState


class EvnexChargePointConnectorMeter(EvnexModel):
    powerType: str  # "AC_1_PHASE"
    updatedDate: datetime
    power: float
    raw_register: float = Field(..., alias="register")
    frequency: float


class Coordinates(EvnexModel):
    latitude: float
    longitude: float


class EvnexAddress(EvnexModel):
    address1: str
    address2: str | None = None
    address3: str | None = None
    city: str | None = None
    postCode: str | None = None
    state: str | None = None
    country: str


class EvnexLocation(EvnexModel):
    id: str
    name: str
    createdDate: datetime
    updatedDate: datetime
    address: EvnexAddress | None = None
    coordinates: Coordinates | None = None
    chargePointCount: int


class EvnexChargePointConnector(EvnexModel):
    powerType: str  # AC_1_PHASE
    connectorId: str
    evseId: str
    updatedDate: datetime
    connectorType: str
    amperage: float
    voltage: float
    connectorFormat: str
    ocppStatus: str
    status: str  # OCCUPIED, CHARGING
    ocppCode: str  # CHARGING
    meter: EvnexChargePointConnectorMeter | None = None


class EvnexChargePointDetails(EvnexModel):
    model: str
    vendor: str
    firmware: str
    iccid: str | None = None


class EvnexChargePointSolarConfig(EvnexModel):
    solarWithSchedule: bool
    powerSensorInstalled: bool
    solarStartExportPower: float
    solarStopImportPower: float


class EvnexChargePointOverrideConfig(EvnexModel):
    chargeNow: bool | Literal["NotSupported"]


class EvnexChargePointStatus(EvnexModel):
    commandResultStatus: str
    chargePointStatus: ChargePointStatus | None = None


class EvnexChargePointStatusResponse(EvnexModel):
    data: EvnexChargePointStatus


class EvnexChargePointEnergyMeterReading(EvnexModel):
    timestamp: datetime
    chargingActivePower: float
    supplyActivePower: float


class EvnexChargePointEnergyMeterReadingResponse(EvnexModel):
    data: EvnexChargePointEnergyMeterReading
    status: str


class EvnexChargePointBase(EvnexModel):
    # Attributes shared by brief and detail endpoints
    id: str
    createdDate: datetime
    updatedDate: datetime
    networkStatusUpdatedDate: datetime
    name: str
    ocppChargePointId: str
    serial: str
    networkStatus: str  # Could probably be an enum ONLINE
    location: EvnexLocation


class EvnexChargePoint(EvnexChargePointBase):
    details: EvnexChargePointDetails
    connectors: list[EvnexChargePointConnector] | None = None
    lastHeard: datetime | None = None
    maxCurrent: float
    tokenRequired: bool
    needsRegistrationInformation: bool


class EvnexGetChargePointsItem(EvnexModel):
    items: list[EvnexChargePoint]


class EvnexGetChargePointsResponse(EvnexModel):
    data: EvnexGetChargePointsItem


class EvnexElectricityCostSegment(EvnexModel):
    cost: float
    start: float


class EvnexChargeProfileSegment(EvnexModel):
    limit: int
    start: int


class EvnexElectricityCost(EvnexModel):
    currency: str
    duration: int | None = None
    costs: list[EvnexElectricityCostSegment]


class EvnexChargePointConfiguration(EvnexModel):
    maxCurrent: float
    plugAndCharge: bool


class EvnexChargePointLoadSchedule(EvnexModel):
    duration: int
    enabled: bool
    timezone: str
    units: str
    chargingProfilePeriods: list[EvnexChargeProfileSegment]


class EvnexChargePointDetail(EvnexChargePointBase):
    configuration: EvnexChargePointConfiguration
    electricityCost: EvnexElectricityCost
    loadSchedule: EvnexChargePointLoadSchedule
    connectors: list[EvnexChargePointConnector]


class EvnexGetChargePointDetailResponse(EvnexModel):
    data: EvnexChargePointDetail


class EvnexChargePointTransaction(EvnexModel):
    id: str
    connectorId: str
    endDate: datetime | None = None
    evseId: str
    powerUsage: float
    reason: str | None = None  # EVDisconnected, Other
    startDate: datetime
    carbonOffset: float | None = None
    electricityCost: EvnexCost | None = None


class EvnexChargePointTransactions(EvnexModel):
    items: list[EvnexChargePointTransaction]


class EvnexGetChargePointTransactionsResponse(EvnexModel):
    data: EvnexChargePointTransactions
