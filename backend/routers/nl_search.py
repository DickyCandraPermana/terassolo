"""Natural-language spatial search router."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.schemas import NLSearchRequest, NLSearchResponse
from backend.services.nl_search import execute_nl_search

router = APIRouter(prefix="/api/v1/search", tags=["nl-search"])


@router.post("/nl", response_model=NLSearchResponse)
def nl_search(
    payload: NLSearchRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> NLSearchResponse:
    spatial_service = request.app.state.spatial_service
    return execute_nl_search(
        query=payload.query,
        db=db,
        spatial_service=spatial_service,
        profile_override=payload.profile,
        limit=payload.limit,
    )
