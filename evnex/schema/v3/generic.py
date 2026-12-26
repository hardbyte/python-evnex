from typing import Generic, TypeVar

from evnex.schema.base import EvnexModel
from evnex.schema.v3.relationships import EvnexRelationships

ResponseDataT = TypeVar("ResponseDataT")


class EvnexV3Include(EvnexModel):
    id: str
    type: str
    attributes: dict


class EvnexV3Data(EvnexModel, Generic[ResponseDataT]):
    id: str
    type: str
    attributes: ResponseDataT
    relationships: EvnexRelationships


class EvnexV3APIResponse(EvnexModel, Generic[ResponseDataT]):
    data: EvnexV3Data[ResponseDataT]
    included: list[EvnexV3Include] | None
