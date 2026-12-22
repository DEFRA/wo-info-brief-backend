from datetime import date

from fastapi import APIRouter, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel, Field

from app.reports.submission_location import SiteLocation


class ReportValidationRoute(APIRoute):
    def get_route_handler(self):
        original_handler = super().get_route_handler()

        async def handle(request: Request):
            try:
                return await original_handler(request)
            except RequestValidationError as exc:
                fields = []
                for issue in exc.errors():
                    location = issue["loc"]
                    if location and location[0] == "body":
                        location = location[1:]
                        fields.append({
                            "field": ".".join(str(part) for part in location) or "body",
                            "message": issue["msg"]
                            })
                return JSONResponse(
                    status_code=400,
                    content={
                        "error": {
                            "code": "VALIDATION_ERROR",
                            "message": "The report contains invalid information.",
                            "fields": fields,
                        }
                    },
                )

        return handle

class ReportSite(SiteLocation):
    grid_ref: str = Field(alias="location", strict=True)
    name: str
    road: str | None = None
    town: str
    description: str

class SatelliteImage(BaseModel):
    file_id: str = Field(alias="fileId")
    capture_date: date = Field(alias="captureDate")

class SatelliteImages(BaseModel):
    before: SatelliteImage
    after: SatelliteImage

class ReportSubmission(BaseModel):
    site: ReportSite
    satellite_images: SatelliteImages = Field(alias="satelliteImages")

router = APIRouter(route_class=ReportValidationRoute)

class ValidationFieldError(BaseModel):
    field: str
    message: str

class ValidationErrorDetails(BaseModel):
    code: str
    message: str
    fields: list[ValidationFieldError]

class ValidationErrorResponse(BaseModel):
    error: ValidationErrorDetails

@router.post(
    "/api/v1/reports",
    response_model=None,
    responses={
        400: {
            "model": ValidationErrorResponse,
            "description": "Invalid report submission."
        }
    },
)

async def submit_report(_report: ReportSubmission) -> None:
    raise HTTPException(
        status_code=501,
        detail="Report submission is not implemented yet.",
    )
