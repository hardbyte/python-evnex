from pydantic import BaseModel, ConfigDict


class EvnexModel(BaseModel):
    """Base for API models.

    Pydantic quotes the offending input in ValidationError messages by default.
    Here that input is account data (email, address, ICP, serial numbers), and
    those messages end up in logs that people paste into bug reports. The field
    path and error type are kept, which is enough to diagnose a schema change.
    """

    model_config = ConfigDict(hide_input_in_errors=True)
