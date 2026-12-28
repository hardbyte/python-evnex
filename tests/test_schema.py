"""Schema regression tests built from captured API payloads."""

import pytest

from evnex.schema.user import EvnexGetUserResponse
from evnex.schema.v3.charge_points import (
    EvnexChargePointConnectorMeter,
    EvnexChargePointSessionAttributes,
)


def test_user_without_name_validates():
    # The API omits the name field entirely for accounts that never set one
    payload = {
        "data": {
            "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
            "createdDate": "2022-01-01T00:00:00Z",
            "updatedDate": "2022-01-01T00:00:00Z",
            "email": "user@example.com",
            "organisations": [],
            "type": "User",
        }
    }
    user = EvnexGetUserResponse.model_validate(payload).data
    assert user.name is None
    assert user.email == "user@example.com"


def test_connector_meter_exposes_supply_active_power():
    # Captured from a live v3 charge point detail response for a charger
    # with the PowerSensor feature (CT clamp) installed
    payload = {
        "currentL1": 24.2,
        "frequency": 50,
        "power": 5380,
        "register": 7502488,
        "supplyActivePower": 7730,
        "updatedDate": "2026-07-16T10:25:00.000Z",
        "voltageL1N": 222.3,
    }
    meter = EvnexChargePointConnectorMeter.model_validate(payload)
    assert meter.supplyActivePower == 7730


def test_connector_meter_without_power_sensor():
    payload = {
        "frequency": 50,
        "power": 5380,
        "register": 7502488,
        "updatedDate": "2026-07-16T10:25:00.000Z",
    }
    meter = EvnexChargePointConnectorMeter.model_validate(payload)
    assert meter.supplyActivePower is None


def test_session_exposes_cost_over_all_tariffs():
    # Captured from a live charge point sessions response (identifiers
    # removed): a solar-surplus session that is 98.7 % solar. The legacy
    # totalCost prices only the 1.3 % grid energy at a stale flat rate;
    # cost.total matches the Evnex app, with solar at the export rate
    payload = {
        "sessionStatus": "COMPLETED",
        "startDate": "2026-12-09T21:00:54.000Z",
        "totalPowerUsage": 7600,
        "electricityCost": {
            "currency": "AUD",
            "tariffs": [{"start": 0, "rate": "0.3541", "type": "Flat"}],
            "tariffType": "Flat",
        },
        "totalCost": {
            "currency": "AUD",
            "amount": "0.0355",
            "distribution": {"flat": 100},
        },
        "totalEnergyUsage": {
            "total": 7600,
            "distributionByTariff": {"solar": 98.7, "flat": 1.3},
        },
        "cost": {
            "distributionByTariff": {"Flat": 4.4, "Solar": 95.6},
            "total": "0.9415",
        },
        "energyUsage": {
            "distributionByTariff": {"Flat": 1.3, "Solar": 98.7},
            "total": 7600,
        },
        "chargingConfiguration": {
            "currency": "AUD",
            "tariffs": {
                "import": {"Flat": {"amount": "0.4136", "type": "TIME_OF_USE"}},
                "export": {"Solar": {"amount": "0.12", "type": "TIME_OF_USE"}},
            },
            "periods": {
                "day": [
                    {"start": 0, "behaviour": {"type": "Solar"}, "importTariff": "Flat"}
                ]
            },
            "repeats": "daily",
        },
    }
    session = EvnexChargePointSessionAttributes.model_validate(payload)
    assert session.totalCost is not None and session.totalCost.amount == 0.0355
    assert session.cost is not None
    assert session.cost.total == 0.9415
    assert session.cost.distributionByTariff == {"Flat": 4.4, "Solar": 95.6}
    assert session.energyUsage is not None
    assert session.energyUsage.distributionByTariff == {"Flat": 1.3, "Solar": 98.7}
    tariffs = session.chargingConfiguration.tariffs
    assert tariffs.import_tariffs["Flat"].amount == 0.4136
    assert tariffs.export_tariffs["Solar"].amount == 0.12


def test_session_without_cost_validates():
    # Older sessions carry only the legacy totalCost
    payload = {
        "sessionStatus": "COMPLETED",
        "startDate": "2024-01-16T20:53:59.000Z",
        "totalPowerUsage": 9200,
        "totalCost": {"currency": "AUD", "amount": "0.168"},
    }
    session = EvnexChargePointSessionAttributes.model_validate(payload)
    assert session.cost is None
    assert session.energyUsage is None
    assert session.chargingConfiguration is None
    assert session.totalCost.amount == 0.168


@pytest.mark.parametrize(
    "attributes",
    [
        {"cost": {}},
        {"cost": {"total": None, "distributionByTariff": None}},
        {"energyUsage": {"total": None, "distributionByTariff": {"Flat": None}}},
        {"chargingConfiguration": {"tariffs": {"import": {}, "export": None}}},
        {"chargingConfiguration": {"tariffs": {"import": {"Flat": {"amount": None}}}}},
    ],
)
def test_incomplete_session_details_do_not_reject_the_session(attributes):
    session = EvnexChargePointSessionAttributes.model_validate(
        {"totalPowerUsage": 10, **attributes}
    )
    assert session.totalPowerUsage == 10


def test_session_tariffs_survive_a_dump():
    session = EvnexChargePointSessionAttributes.model_validate(
        {"chargingConfiguration": {"tariffs": {"import": {"Flat": {"amount": "0.4"}}}}}
    )
    dumped = session.model_dump(mode="json")
    assert EvnexChargePointSessionAttributes.model_validate(dumped) == session
