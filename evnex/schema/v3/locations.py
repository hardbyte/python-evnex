from datetime import datetime

from pydantic import Field

from evnex.schema.base import EvnexModel


class EvnexLocationAddress(EvnexModel):
    address1: str | None = None
    address2: str | None = None
    city: str | None = None
    postCode: str | None = None
    state: str | None = None
    country: str | None = None


class EvnexLocationCoordinates(EvnexModel):
    latitude: str | None = None
    longitude: str | None = None


class EvnexLocationIcpDetails(EvnexModel):
    electricityRetailer: str | None = None
    electricityDistributor: str | None = None
    networkConnectionPoint: str | None = None


class EvnexLocationAttributes(EvnexModel):
    name: str
    address: EvnexLocationAddress | None = None
    coordinates: EvnexLocationCoordinates | None = None
    isPublic: bool | None = None
    updated: datetime | None = None
    created: datetime | None = None
    icpNumber: str | None = None
    icpDetails: EvnexLocationIcpDetails | None = None
    timeZone: str | None = None


class EvnexLocationChargePointRef(EvnexModel):
    type: str
    id: str


class EvnexLocationChargePoints(EvnexModel):
    data: list[EvnexLocationChargePointRef] = Field(default_factory=list)


class EvnexLocationRelationships(EvnexModel):
    chargePoints: EvnexLocationChargePoints = Field(
        default_factory=EvnexLocationChargePoints
    )


class EvnexLocation(EvnexModel):
    id: str
    type: str
    attributes: EvnexLocationAttributes
    relationships: EvnexLocationRelationships = Field(
        default_factory=EvnexLocationRelationships
    )


class EvnexGetLocationsResponse(EvnexModel):
    data: list[EvnexLocation]
