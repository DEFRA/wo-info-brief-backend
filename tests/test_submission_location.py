import pydantic
import pytest

from app.reports import submission_location


@pytest.mark.parametrize(
    "grid_reference", ["TQ 30000 80000", "tq 300 800", "TQ3000080000"],
)

def test_grid_reference_preserves_submitted_text(grid_reference: str) -> None:
    location = submission_location.SiteLocation.model_validate(
        {"gridRef": grid_reference}
    )

    assert location.grid_ref == grid_reference
    assert location.model_dump(by_alias=True) == {"gridRef": grid_reference}

@pytest.mark.parametrize(
    "site",
    [
        {},
        {"gridRef": 530000},
        {"gridRef": ""},
        {"gridRef": "TQ 300 80"},
        {"gridRef": "TQ 300000 800000"},
        {"gridRef": "TQ300"},
        {"gridRef": "XX 30000 80000"},
        {"gridRef": "TI 30000 80000"},
    ],
)

def test_invalid_location_reports_grid_reference_field(site: dict[str, object]) -> None:
    with pytest.raises(pydantic.ValidationError) as error:
        submission_location.SiteLocation.model_validate(site)

    assert [issue["loc"] for issue in error.value.errors()] == [("gridRef",)]
