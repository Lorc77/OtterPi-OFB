"""
Datenschutz-Vorschau-Endpunkt.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from admin import state
from filters import FilterParam, ModeFilterParam, PrivacyFilter, PrivacyFilterConfig

router = APIRouter()


class FilterParamRequest(BaseModel):
    """Ein Filter-Parameter."""

    enabled: bool = False
    value: int | None = None


class ModeFilterParamRequest(BaseModel):
    """Ein Filter-Parameter mit Modus."""

    enabled: bool = False
    mode: str = "all"


class PreviewRequest(BaseModel):
    """Anfrage für die Vorschau."""

    max_age_years: FilterParamRequest = Field(default_factory=lambda: FilterParamRequest(value=120))
    embargo_years: FilterParamRequest = Field(default_factory=lambda: FilterParamRequest(value=30))
    exclude_unknown_dates: FilterParamRequest = Field(default_factory=FilterParamRequest)
    exclude_events_with_excluded_person: FilterParamRequest = Field(
        default_factory=FilterParamRequest
    )
    exclude_families_with_excluded_person: ModeFilterParamRequest = Field(
        default_factory=ModeFilterParamRequest
    )
    reference_year: int = 2026


@router.post("/api/preview")
def preview(req: PreviewRequest) -> dict:
    """Berechnet die Filter-Wirkung (Vorschau)."""
    if state.ofb is None:
        raise HTTPException(status_code=400, detail="Kein Import vorhanden")
    config = build_config(req)
    result = PrivacyFilter(config).apply(state.ofb)
    reasons = dict(list(result.person_reasons.items())[:100])
    return {
        "excluded_persons": len(result.excluded_persons),
        "excluded_events": len(result.excluded_events),
        "excluded_families": len(result.excluded_families),
        "person_reasons": reasons,
    }


def build_config(req: PreviewRequest) -> PrivacyFilterConfig:
    """Baut die Filter-Konfiguration aus der Anfrage."""
    return PrivacyFilterConfig(
        max_age_years=FilterParam(enabled=req.max_age_years.enabled, value=req.max_age_years.value),
        embargo_years=FilterParam(enabled=req.embargo_years.enabled, value=req.embargo_years.value),
        exclude_unknown_dates=FilterParam(enabled=req.exclude_unknown_dates.enabled),
        exclude_events_with_excluded_person=FilterParam(
            enabled=req.exclude_events_with_excluded_person.enabled
        ),
        exclude_families_with_excluded_person=ModeFilterParam(
            enabled=req.exclude_families_with_excluded_person.enabled,
            mode=req.exclude_families_with_excluded_person.mode,
        ),
        reference_year=req.reference_year,
    )
