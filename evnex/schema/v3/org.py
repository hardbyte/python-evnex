from evnex.schema.base import EvnexModel
from evnex.schema.org import EvnexOrgSummaryStatus


class EvnexOrgConnectorSummaryAttributes(EvnexModel):
    # Same per-status connector counts as the flat EvnexOrgSummaryStatus, just
    # nested one level deeper in this endpoint's JSON:API-style response.
    connectors: EvnexOrgSummaryStatus


class EvnexOrgConnectorSummaryData(EvnexModel):
    attributes: EvnexOrgConnectorSummaryAttributes


class EvnexGetOrgConnectorSummaryResponse(EvnexModel):
    data: EvnexOrgConnectorSummaryData
