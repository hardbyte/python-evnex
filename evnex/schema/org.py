from datetime import datetime
from typing import Any

from evnex.schema.base import EvnexModel
from evnex.schema.cost import EvnexCost


class EvnexOrgBrief(EvnexModel):
    id: str
    isDefault: bool
    role: int
    createdDate: datetime
    name: str
    slug: str
    tier: int
    tierDetails: Any = None
    updatedDate: datetime
    namespacePrefix: str | None = None


class EvnexOrgInsightEntry(EvnexModel):
    carbonOffset: float
    carbonUsage: float | None = None
    cost: EvnexCost
    duration: int
    # Watt-hours, like all energy figures in this API (the official app
    # and integrations render these via Wh sensors)
    powerUsage: float
    sessions: int
    startDate: datetime


class EvnexInsightAttributeWrapper(EvnexModel):
    attributes: EvnexOrgInsightEntry


class EvnexOrgSummaryStatus(EvnexModel):
    charging: int
    available: int
    disabled: int
    faulted: int
    occupied: int
    offline: int
    reserved: int


class EvnexGetOrgInsights(EvnexModel):
    data: list[EvnexInsightAttributeWrapper]


class EvnexGetOrgSummaryStatusResponse(EvnexModel):
    data: EvnexOrgSummaryStatus
