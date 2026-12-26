from evnex.schema.base import EvnexModel


class EvnexRelationship(EvnexModel):
    id: str
    type: str


class EvnexRelationshipWrapper(EvnexModel):
    data: EvnexRelationship | None = None


class EvnexRelationships(EvnexModel):
    chargePoint: EvnexRelationshipWrapper | None = None
    location: EvnexRelationshipWrapper | None = None
    organisation: EvnexRelationshipWrapper | None = None
