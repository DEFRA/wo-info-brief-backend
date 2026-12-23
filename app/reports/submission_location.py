import re

import pydantic

_GRID_REFERENCE_PATTERN: re.Pattern = re.compile(
    r"[HNOST][A-HJ-Z][ \t]*([0-9]{1,10})(?:[ \t]+([0-9]{1,5}))?",
    re.IGNORECASE | re.ASCII,
)


class SiteLocation(pydantic.BaseModel):
    """Validate the grid reference supplied for the initial site location."""

    model_config = pydantic.ConfigDict(extra="forbid")
    grid_ref: str = pydantic.Field(alias="gridRef", strict=True)

    @pydantic.field_validator("grid_ref")
    @classmethod
    def validate_grid_reference(cls, value: str) -> str:
        match = _GRID_REFERENCE_PATTERN.fullmatch(value.strip())
        if match is not None:
            first, second = match.groups()
            if second is None and len(first) % 2 == 0:
                return value
            if second is not None and len(first) == len(second):
                return value

        message = "Enter an OS grid reference such as TQ 30000 80000"
        raise ValueError(message)
