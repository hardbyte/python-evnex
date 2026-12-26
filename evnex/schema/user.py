from datetime import datetime
from typing import Literal
from uuid import UUID

from evnex.schema.base import EvnexModel
from evnex.schema.org import EvnexOrgBrief


class EvnexUserDetail(EvnexModel):
    id: UUID
    createdDate: datetime
    updatedDate: datetime
    # The API omits name entirely for accounts that never set one
    name: str | None = None
    email: str
    organisations: list[EvnexOrgBrief]
    type: Literal["User", "Installer"] = "User"


class EvnexGetUserResponse(EvnexModel):
    data: EvnexUserDetail
