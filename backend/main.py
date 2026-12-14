"""FastAPI geospatial service for TerasSolo (Solo Raya 0-knowledge residential finder)."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from backend.schemas import (
    AlternativeRequest,
    AlternativeResponse,
    AnchorPointInput,
    AnchorPreset,
    BoundaryResponse,
    FloodFilterType,
    HealthResponse,
    HexgridResponse,
    InspectResponse,
    MethodologyResponse,
    ProfileMetadata,
    ProfileType,
    RegionFilterType,
    RoadsResponse,
    SearchResultItem,
)
from backend.services.spatial import SpatialService

ROOT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = ROOT_DIR / "data" / "processed" / "terassolo.duckdb"
FRONTEND_DIST = (ROOT_DIR / "frontend" / "dist").resolve()

service = SpatialService(DB_PATH)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    service.close()


app = FastAPI(
    title="TerasSolo API",
    description="Solo Raya Residential Orientation, Anchor-Aware Fit Scoring & K-Means Archetype API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "https://terassolo.thearinazs.my.id",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health", response_model=HealthResponse)
def health() -> HealthResponse:
    if not DB_PATH.exists():
        raise HTTPException(status_code=503, detail="DuckDB store not built. Run pipelines/build_terassolo_db.py.")
    return service.get_health()


@app.get("/api/v1/profiles", response_model=list[ProfileMetadata])
def profiles() -> list[ProfileMetadata]:
    return service.get_profiles()


@app.get("/api/v1/anchors", response_model=list[AnchorPreset])
def anchors() -> list[AnchorPreset]:
    return service.get_anchor_presets()


@app.get("/api/v1/methodology", response_model=MethodologyResponse)
def methodology() -> MethodologyResponse:
    return service.get_methodology()


@app.get("/api/v1/boundary", response_model=BoundaryResponse)
def boundary() -> BoundaryResponse:
    res = service.get_boundary()
    if res is None:
        raise HTTPException(status_code=404, detail="Administrative boundary not loaded.")
    return res


@app.get("/api/v1/roads", response_model=RoadsResponse)
def official_roads(tier: str = Query(default="major", pattern="^(major|all)$")) -> RoadsResponse:
    return service.get_official_roads(tier=tier)


@app.get("/api/v1/search", response_model=list[SearchResultItem])
def search(
    q: str = Query(default="", max_length=100),
    limit: int = Query(default=8, ge=1, le=20),
) -> list[SearchResultItem]:
    return service.search_locations(query=q, limit=limit)


def _parse_anchors_query(
    anchors_json: Optional[str],
    anchor_lat: Optional[float],
    anchor_lon: Optional[float],
) -> list[AnchorPointInput]:
    if anchors_json:
        try:
            raw = json.loads(anchors_json)
        except json.JSONDecodeError as exc:
            raise HTTPException(status_code=422, detail="Parameter 'anchors' bukan JSON yang valid.") from exc
        if not isinstance(raw, list):
            raise HTTPException(status_code=422, detail="Parameter 'anchors' harus berupa array JSON.")
        if len(raw) > 4:
            raise HTTPException(status_code=422, detail="Maksimal 4 titik tujuan dalam sekali simulasi.")
        parsed: list[AnchorPointInput] = []
        for item in raw:
            try:
                parsed.append(AnchorPointInput.model_validate(item))
            except ValidationError as exc:
                raise HTTPException(status_code=422, detail=f"Koordinat titik tujuan tidak valid: {exc}") from exc
        return parsed
    if anchor_lat is not None and anchor_lon is not None:
        return [AnchorPointInput(label="Titik Tujuan", lat=anchor_lat, lon=anchor_lon)]
    return []


@app.get("/api/v1/hexgrid", response_model=HexgridResponse)
def hexgrid(
    profile: ProfileType = Query(default="keluarga_muda"),
    anchor_lat: Optional[float] = Query(default=None, ge=-8.0, le=-7.2),
    anchor_lon: Optional[float] = Query(default=None, ge=110.5, le=111.2),
    anchors: Optional[str] = Query(default=None, max_length=2000),
    flood_filter: FloodFilterType = Query(default="all"),
    region_filter: RegionFilterType = Query(default="all"),
) -> HexgridResponse:
    resolved_anchors = _parse_anchors_query(anchors, anchor_lat, anchor_lon)
    cells, top_recs = service.get_hexgrid(
        profile=profile,
        anchor_lat=anchor_lat,
        anchor_lon=anchor_lon,
        anchors=resolved_anchors,
        flood_filter=flood_filter,
        region_filter=region_filter,
    )
    return HexgridResponse(
        profile=profile,
        anchor_lat=resolved_anchors[0].lat if resolved_anchors else None,
        anchor_lon=resolved_anchors[0].lon if resolved_anchors else None,
        anchors=resolved_anchors,
        count=len(cells),
        cells=cells,
        top_recommendations=top_recs,
    )


@app.get("/api/v1/inspect/{h3_id}", response_model=InspectResponse)
def inspect(
    h3_id: str,
    profile: ProfileType = Query(default="keluarga_muda"),
    anchor_lat: Optional[float] = Query(default=None, ge=-8.0, le=-7.2),
    anchor_lon: Optional[float] = Query(default=None, ge=110.5, le=111.2),
    anchors: Optional[str] = Query(default=None, max_length=2000),
) -> InspectResponse:
    resolved_anchors = _parse_anchors_query(anchors, anchor_lat, anchor_lon)
    res = service.inspect_cell(
        h3_id=h3_id,
        profile=profile,
        anchor_lat=anchor_lat,
        anchor_lon=anchor_lon,
        anchors=resolved_anchors,
    )
    if res is None:
        raise HTTPException(status_code=404, detail=f"H3 cell '{h3_id}' not found.")
    return res


@app.post("/api/v1/alternatives", response_model=AlternativeResponse)
def alternatives(payload: AlternativeRequest) -> AlternativeResponse:
    res = service.find_alternatives(
        h3_id=payload.h3_id,
        profile=payload.profile,
        anchor_lat=payload.anchor_lat,
        anchor_lon=payload.anchor_lon,
        anchors=payload.anchors,
        max_shift_meters=payload.max_shift_meters,
    )
    if res is None:
        raise HTTPException(status_code=404, detail="No alternative candidate found within shift radius.")
    return res


if (FRONTEND_DIST / "index.html").is_file():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found.")
        if full_path:
            candidate = (FRONTEND_DIST / full_path).resolve()
            if candidate.is_relative_to(FRONTEND_DIST) and candidate.is_file():
                return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
