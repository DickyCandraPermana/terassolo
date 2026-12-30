"""Natural-language spatial search router with rate limiting and audit logging."""

from __future__ import annotations

import json
import logging
from typing import Optional

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from backend.auth import get_optional_user, rate_limit
from backend.db import get_db
from backend.models import NLQueryLog, User
from backend.schemas import NLSearchRequest, NLSearchResponse
from backend.services.nl_search import execute_nl_search

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/search", tags=["nl-search"])


@router.post(
    "/nl",
    response_model=NLSearchResponse,
    dependencies=[Depends(rate_limit("nl_search", 40, 60))],
)
def nl_search(
    payload: NLSearchRequest,
    request: Request,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> NLSearchResponse:
    spatial_service = request.app.state.spatial_service
    res = execute_nl_search(
        query=payload.query,
        db=db,
        spatial_service=spatial_service,
        profile_override=payload.profile,
        limit=payload.limit,
    )
    try:
        db.add(
            NLQueryLog(
                user_id=user.id if user else None,
                query_text=payload.query[:400],
                parser_mode=res.parser_mode,
                exact_match_count=res.exact_match_count,
                relaxed=res.relaxed,
                returned_count=len(res.listings),
                latency_ms=res.latency_ms,
                unresolved_anchors_json=json.dumps(res.unresolved_anchors, ensure_ascii=False),
            )
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        logger.warning("Failed to persist NLQueryLog: %s", exc)
    return res
