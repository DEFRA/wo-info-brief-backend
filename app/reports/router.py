from fastapi import APIRouter, HTTPException, Depends
from fastapi import Request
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

class ReportSubmission(BaseModel):
    site: ReportSite

router = APIRouter(route_class=ReportValidationRoute)

@router.post("/api/v1/reports")
async def submit_report(report: ReportSubmission) -> None:
    raise HTTPException(
        status_code=501,
        detail="Report submission is not implemented yet.",
    )
