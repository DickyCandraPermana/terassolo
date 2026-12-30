"""Integration tests for TerasSolo multi-role auth, listings lifecycle, admin moderation, and NL search."""

from __future__ import annotations

import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.db import Base, _resolve_session_factory, dispose_runtime_engines, resolve_engine
from backend.main import DB_PATH, app
from backend.models import PropertyListing
from pipelines.seed_app_db import seed_database


@pytest.fixture()
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_terassolo.db"
    db_url = f"sqlite:///{db_file.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", db_url)
    monkeypatch.setenv("JWT_SECRET", "test-secret-for-terassolo-at-least-32-chars!!")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    engine = resolve_engine()
    Base.metadata.create_all(bind=engine)
    factory = _resolve_session_factory()
    with factory() as db:
        seed_database(db, duckdb_path=DB_PATH)

    with TestClient(app) as client:
        yield client

    dispose_runtime_engines(db_url)


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_register_rejects_admin_role(isolated_client: TestClient):
    res = isolated_client.post(
        "/api/v1/auth/register",
        json={
            "email": "attacker@example.com",
            "password": "StrongPassword123!",
            "full_name": "Evil Admin",
            "role": "admin",
        },
    )
    assert res.status_code == 422


def test_rbac_user_and_cross_agent_isolation(isolated_client: TestClient):
    user_token = _login(isolated_client, "pendatang@terassolo.local", "UserDemo2026!")
    agent_solo_token = _login(isolated_client, "agen.solo@terassolo.local", "AgenDemo2026!")
    agent_sub_token = _login(isolated_client, "agen.penyangga@terassolo.local", "AgenDemo2026!")

    assert isolated_client.get("/api/v1/agent/listings", headers=_auth_header(user_token)).status_code == 403
    assert isolated_client.get("/api/v1/admin/listings", headers=_auth_header(user_token)).status_code == 403
    assert isolated_client.get("/api/v1/admin/listings", headers=_auth_header(agent_solo_token)).status_code == 403

    # Agent A creates listing -> Agent B must get 403 trying to update or delete it
    created = isolated_client.post(
        "/api/v1/agent/listings",
        headers=_auth_header(agent_solo_token),
        json={
            "title": "Rumah Uji Kepemilikan Agen Solo",
            "property_type": "rumah",
            "transaction_type": "jual",
            "price_idr": 750_000_000,
            "price_period": "total",
            "land_area_m2": 120,
            "building_area_m2": 75,
            "kabupaten_kota": "Kota Surakarta",
            "lat": -7.5580,
            "lon": 110.8220,
        },
    )
    assert created.status_code == 201, created.text
    listing_id = created.json()["id"]

    assert (
        isolated_client.patch(
            f"/api/v1/agent/listings/{listing_id}",
            headers=_auth_header(agent_sub_token),
            json={"title": "Dibajak Agen Lain"},
        ).status_code
        == 403
    )
    assert (
        isolated_client.delete(
            f"/api/v1/agent/listings/{listing_id}",
            headers=_auth_header(agent_sub_token),
        ).status_code
        == 403
    )


def test_listing_lifecycle_moderation_lead_click_and_availability(isolated_client: TestClient):
    agent_token = _login(isolated_client, "agen.solo@terassolo.local", "AgenDemo2026!")
    admin_token = _login(isolated_client, "admin@terassolo.local", "AdminDemo2026!")

    created = isolated_client.post(
        "/api/v1/agent/listings",
        headers=_auth_header(agent_token),
        json={
            "title": "Kontrakan Baru Siklus Hidup Lengkap",
            "property_type": "kontrakan",
            "transaction_type": "sewa",
            "price_idr": 24_000_000,
            "price_period": "tahun",
            "land_area_m2": 100,
            "building_area_m2": 65,
            "kabupaten_kota": "Kota Surakarta",
            "lat": -7.5565,
            "lon": 110.8250,
        },
    )
    assert created.status_code == 201
    item = created.json()
    assert item["moderation_status"] == "pending"
    lid = item["id"]

    # Hidden from public before approval
    public_before = isolated_client.get("/api/v1/listings?limit=300").json()
    assert all(x["id"] != lid for x in public_before)

    # Admin approves
    mod = isolated_client.patch(
        f"/api/v1/admin/listings/{lid}/moderate",
        headers=_auth_header(admin_token),
        json={"moderation_status": "approved", "moderation_note": "Valid"},
    )
    assert mod.status_code == 200
    assert mod.json()["moderation_status"] == "approved"

    # Public now sees it
    public_after = isolated_client.get("/api/v1/listings?limit=300").json()
    assert any(x["id"] == lid for x in public_after)

    # Lead click increments counter
    click = isolated_client.post(f"/api/v1/listings/{lid}/lead-click", json={"source": "inspector"})
    assert click.status_code == 200
    assert click.json()["total_clicks"] == 1

    # Agent sees lead_clicks_count == 1
    agent_list = isolated_client.get("/api/v1/agent/listings", headers=_auth_header(agent_token)).json()
    matched = next(x for x in agent_list if x["id"] == lid)
    assert matched["lead_clicks_count"] == 1

    # Mark tersewa -> excluded from default only_available=True public listings
    upd = isolated_client.patch(
        f"/api/v1/agent/listings/{lid}",
        headers=_auth_header(agent_token),
        json={"availability_status": "tersewa"},
    )
    assert upd.status_code == 200
    public_avail = isolated_client.get("/api/v1/listings?limit=300").json()
    assert all(x["id"] != lid for x in public_avail)


def test_nl_search_pak_harry_sma1_constraint_relaxation_and_zero_hallucination(isolated_client: TestClient):
    res = isolated_client.post(
        "/api/v1/search/nl",
        json={"query": "Cari tanah minimal 300 m² di Solo dekat SMA 1"},
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["parsed"]["property_type"] == "tanah"
    assert data["parsed"]["min_land_area_m2"] == 300
    assert any("SMA Negeri 1 Surakarta" in a["name"] for a in data["parsed"]["anchors"])
    assert data["exact_match_count"] == 0
    assert data["relaxed"] is True
    assert len(data["listings"]) > 0
    assert len(data["relaxation_steps"]) > 0
    assert len(data["recommended_cells"]) > 0

    # Verify 0% hallucinated IDs against transactional DB
    factory = _resolve_session_factory()
    with factory() as db:
        valid_ids = set(db.scalars(select(PropertyListing.id)).all())
    assert all(item["id"] in valid_ids for item in data["listings"])


def test_nl_search_multi_constraint_and_curated_anchors(isolated_client: TestClient):
    res = isolated_client.post(
        "/api/v1/search/nl",
        json={"query": "Rumah keluarga bebas banjir di Colomadu di bawah 900 juta"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["parsed"]["property_type"] == "rumah"
    assert data["parsed"]["avoid_flood_high"] is True
    assert data["parsed"]["max_price_idr"] == 900_000_000
    assert data["parsed"]["kabupaten_kota"] == "Kab. Karanganyar"

    anchors = isolated_client.get("/api/v1/anchors").json()
    assert len(anchors) >= 30
    assert any("SMA Negeri 1 Surakarta" in a["label"] for a in anchors)

    search_sma1 = isolated_client.get("/api/v1/search?q=SMA%201").json()
    assert len(search_sma1) > 0
    assert search_sma1[0]["label"] == "SMA Negeri 1 Surakarta"


def test_admin_anchor_crud(isolated_client: TestClient):
    admin_token = _login(isolated_client, "admin@terassolo.local", "AdminDemo2026!")
    created = isolated_client.post(
        "/api/v1/admin/anchors",
        headers=_auth_header(admin_token),
        json={
            "slug": "sman-2-surakarta-test",
            "name": "SMA Negeri 2 Surakarta",
            "aliases": ["SMA 2", "SMAN 2"],
            "category": "Sekolah",
            "sublabel": "Jl. Monginsidi",
            "kabupaten_kota": "Kota Surakarta",
            "lat": -7.5579,
            "lon": 110.8235,
            "is_verified": True,
        },
    )
    assert created.status_code == 201, created.text
    aid = created.json()["id"]
    patched = isolated_client.patch(
        f"/api/v1/admin/anchors/{aid}",
        headers=_auth_header(admin_token),
        json={"name": "SMA Negeri 2 Surakarta (Terverifikasi)", "aliases": ["SMA 2 Solo", "SMAN 2"]},
    )
    assert patched.status_code == 200, patched.text
    assert patched.json()["name"] == "SMA Negeri 2 Surakarta (Terverifikasi)"
    assert "SMA 2 Solo" in patched.json()["aliases"]

    # Public listings pagination
    page1 = isolated_client.get("/api/v1/listings?offset=0&limit=3").json()
    page2 = isolated_client.get("/api/v1/listings?offset=3&limit=3").json()
    assert len(page1) == 3 and len(page2) == 3
    assert {x["id"] for x in page1}.isdisjoint({x["id"] for x in page2})

    assert (
        isolated_client.delete(
            f"/api/v1/admin/anchors/{aid}",
            headers=_auth_header(admin_token),
        ).status_code
        == 204
    )


def test_area_summary_and_local_latency(isolated_client: TestClient):
    t0 = time.perf_counter()
    hg = isolated_client.get("/api/v1/hexgrid?profile=keluarga_muda")
    hg_ms = (time.perf_counter() - t0) * 1000.0
    assert hg.status_code == 200
    cells = hg.json()["cells"]
    assert len(cells) >= 2000

    sample_h3 = hg.json()["top_recommendations"][0]["h3_id"]
    t1 = time.perf_counter()
    insp = isolated_client.get(f"/api/v1/inspect/{sample_h3}?profile=keluarga_muda")
    insp_ms = (time.perf_counter() - t1) * 1000.0
    assert insp.status_code == 200

    summary = isolated_client.get(f"/api/v1/listings/area-summary/{sample_h3}?radius_km=2.0")
    assert summary.status_code == 200
    assert "active_count" in summary.json()
    # Generous smoke bound for local CI/Windows runner
    assert hg_ms < 2500
    assert insp_ms < 1000


def test_llm_parser_no_anchor_truncation_and_tracks_unresolved(monkeypatch):
    """Regression lock for GAP-01: all curated landmarks are sent to LLM and unknown anchors are reported."""
    import json
    from backend.models import AnchorLandmark
    from backend.services import nl_search as nl_mod

    landmarks = [
        AnchorLandmark(
            id=i + 1,
            slug=f"landmark-{i + 1}",
            name=f"Landmark Solo {i + 1}",
            aliases_json="[]",
            category="Sekolah",
            sublabel="Solo",
            kabupaten_kota="Kota Surakarta",
            lat=-7.56 + (i * 0.001),
            lon=110.82 + (i * 0.001),
            is_verified=True,
        )
        for i in range(32)
    ]

    captured_prompt = {}

    class _FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "intent": "find_listing",
                                    "property_type": "rumah",
                                    "transaction_type": "jual",
                                    "min_land_area_m2": 100,
                                    "max_price_idr": 900000000,
                                    "price_period": "total",
                                    "avoid_flood_high": True,
                                    "region_filter": "all",
                                    "kabupaten_kota": None,
                                    "profile": "keluarga_muda",
                                    "far_from_center_ok": False,
                                    "anchors": [
                                        {"name": "Landmark Solo 32", "max_km": 2.0},
                                        {"name": "Tempat Fiktif Tidak Ada", "max_km": 1.5},
                                    ],
                                }
                            )
                        }
                    }
                ]
            }

    class _FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, headers=None, json=None, **kwargs):
            captured_prompt["system"] = json["messages"][0]["content"]
            return _FakeResp()

    monkeypatch.setenv("OPENAI_API_KEY", "test-key-not-real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(nl_mod.httpx, "Client", _FakeClient)

    parsed = nl_mod._try_llm_parse("cari rumah dekat Landmark Solo 32", landmarks)
    assert parsed is not None
    # Landmark #32 must be present in prompt (no [:24] truncation)
    assert "Landmark Solo 32" in captured_prompt["system"]
    # Known landmark resolved with DB coordinates; unknown landmark never hallucinated
    assert len(parsed.anchors) == 1
    assert parsed.anchors[0].slug == "landmark-32"
    assert parsed.unresolved_anchors == ["Tempat Fiktif Tidak Ada"]


def test_gemini_empty_llm_model_env_falls_back_to_default(monkeypatch):
    """Regression lock: empty LLM_MODEL='' from Docker Compose must not build models/:generateContent."""
    import json
    from backend.services import nl_search as nl_mod

    captured_url = {}

    class _FakeGeminiResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": json.dumps(
                                        {
                                            "intent": "find_listing",
                                            "property_type": "rumah",
                                            "transaction_type": "jual",
                                            "min_land_area_m2": None,
                                            "max_price_idr": 900000000,
                                            "price_period": "total",
                                            "avoid_flood_high": True,
                                            "region_filter": None,
                                            "kabupaten_kota": None,
                                            "profile": None,
                                            "far_from_center_ok": None,
                                            "anchors": [],
                                        }
                                    )
                                }
                            ]
                        }
                    }
                ]
            }

    class _FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, **kwargs):
            captured_url["url"] = url
            return _FakeGeminiResp()

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setenv("LLM_MODEL", "")
    monkeypatch.setattr(nl_mod.httpx, "Client", _FakeClient)

    parsed = nl_mod._try_llm_parse("rumah bebas banjir di bawah 900 juta", [])
    assert parsed is not None
    assert "models/gemini-2.5-flash-lite:generateContent" in captured_url["url"]


def test_phase2_auth_refresh_logout_revocation_and_listing_remoderation(isolated_client: TestClient):
    """Verify GAP-04: /auth/refresh, token_version revocation on logout, is_dummy=False, and re-moderation on edit."""
    # Login as agent1 -> sets refresh cookie
    login_res = isolated_client.post(
        "/api/v1/auth/login",
        json={"email": "agen.solo@terassolo.local", "password": "AgenDemo2026!"},
    )
    assert login_res.status_code == 200
    token1 = login_res.json()["access_token"]

    # Refresh token rotates session cleanly
    ref = isolated_client.post("/api/v1/auth/refresh")
    assert ref.status_code == 200, ref.text
    token2 = ref.json()["access_token"]
    assert token2

    # Agent creates real listing -> is_dummy must be False
    created = isolated_client.post(
        "/api/v1/agent/listings",
        headers=_auth_header(token2),
        json={
            "title": "Rumah Baru Baturan Fase 2",
            "property_type": "rumah",
            "transaction_type": "jual",
            "price_idr": 750_000_000,
            "price_period": "total",
            "land_area_m2": 120,
            "building_area_m2": 85,
            "bedrooms": 3,
            "bathrooms": 2,
            "address_hint": "Baturan, Colomadu",
            "kabupaten_kota": "Kab. Karanganyar",
            "lat": -7.535,
            "lon": 110.785,
        },
    )
    assert created.status_code == 201, created.text
    lid = created.json()["id"]
    assert created.json()["is_dummy"] is False
    assert created.json()["moderation_status"] == "pending"

    # Admin approves it
    admin_tok = _login(isolated_client, "admin@terassolo.local", "AdminDemo2026!")
    mod = isolated_client.patch(
        f"/api/v1/admin/listings/{lid}/moderate",
        headers=_auth_header(admin_tok),
        json={"moderation_status": "approved", "moderation_note": "OK"},
    )
    assert mod.status_code == 200
    assert mod.json()["moderation_status"] == "approved"

    # Agent edits substantive field (price_idr) -> must reset to pending
    upd = isolated_client.patch(
        f"/api/v1/agent/listings/{lid}",
        headers=_auth_header(token2),
        json={"price_idr": 790_000_000},
    )
    assert upd.status_code == 200
    assert upd.json()["moderation_status"] == "pending"

    # Logout must increment token_version and immediately revoke token1 & token2
    out = isolated_client.post("/api/v1/auth/logout", headers=_auth_header(token2))
    assert out.status_code == 200
    assert isolated_client.get("/api/v1/auth/me", headers=_auth_header(token2)).status_code == 401
    assert isolated_client.get("/api/v1/auth/me", headers=_auth_header(token1)).status_code == 401


def test_phase2_nl_logs_admin_health_saved_comparisons_and_coverage_note(isolated_client: TestClient):
    """Verify GAP-05 (nl_query_logs, saved_comparisons) & GAP-06 (official_data_coverage_note)."""
    # Run an NL query -> should persist NLQueryLog
    nl = isolated_client.post(
        "/api/v1/search/nl",
        json={"query": "cari kos murah dekat UNS", "limit": 5},
    )
    assert nl.status_code == 200

    admin_tok = _login(isolated_client, "admin@terassolo.local", "AdminDemo2026!")
    health = isolated_client.get("/api/v1/admin/nl-health", headers=_auth_header(admin_tok))
    assert health.status_code == 200
    hdata = health.json()
    assert hdata["total_queries"] >= 1
    assert hdata["avg_latency_ms"] >= 0

    # Saved comparisons CRUD for user role
    user_tok = _login(isolated_client, "pendatang@terassolo.local", "UserDemo2026!")
    hg = isolated_client.get("/api/v1/hexgrid?profile=keluarga_muda").json()
    h3_sample = [c["h3_id"] for c in hg["top_recommendations"][:2]]

    sc = isolated_client.post(
        "/api/v1/comparisons",
        headers=_auth_header(user_tok),
        json={"label": "Kandidat Keluarga Solo", "profile": "keluarga_muda", "h3_ids": h3_sample},
    )
    assert sc.status_code == 201, sc.text
    cid = sc.json()["id"]
    listed = isolated_client.get("/api/v1/comparisons", headers=_auth_header(user_tok))
    assert listed.status_code == 200
    assert any(x["id"] == cid for x in listed.json())
    assert isolated_client.delete(f"/api/v1/comparisons/{cid}", headers=_auth_header(user_tok)).status_code == 204

    # Official data coverage note present on inspect
    insp = isolated_client.get(f"/api/v1/inspect/{h3_sample[0]}?profile=keluarga_muda")
    assert insp.status_code == 200
    assert len(insp.json()["official_data_coverage_note"]) > 20

