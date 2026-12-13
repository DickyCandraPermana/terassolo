"""FastAPI endpoint & scoring invariant tests for TerasSolo."""

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_profiles_methodology_and_anchors():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["total_cells"] >= 1500
    assert data["kota_cells"] >= 400
    assert data["penyangga_cells"] >= 1000
    assert len(data["profiles"]) == 3

    rm = client.get("/api/v1/methodology")
    assert rm.status_code == 200
    meth = rm.json()
    assert len(meth["archetypes"]) == 5
    assert meth["silhouette_score"] > 0.1

    ra = client.get("/api/v1/anchors")
    assert ra.status_code == 200
    presets = ra.json()
    assert len(presets) >= 8
    for preset in presets:
        ri = client.get(
            f"/api/v1/inspect/{preset['h3_id']}?profile=keluarga_muda&anchor_lat={preset['lat']}&anchor_lon={preset['lon']}"
        )
        assert ri.status_code == 200, f"Preset {preset['id']} ({preset['h3_id']}) failed inspect"


def test_search_and_hexgrid_dynamic_anchor():
    rs = client.get("/api/v1/search?q=Kartasura")
    assert rs.status_code == 200
    hits = rs.json()
    assert len(hits) >= 1

    # Score around UNS Kentingan (-7.5588, 110.8565) vs Kartasura (-7.5553, 110.7410)
    r_uns = client.get("/api/v1/hexgrid?profile=perantau_awal&anchor_lat=-7.5588&anchor_lon=110.8565")
    r_kts = client.get("/api/v1/hexgrid?profile=perantau_awal&anchor_lat=-7.5553&anchor_lon=110.7410")
    assert r_uns.status_code == 200 and r_kts.status_code == 200

    d_uns = r_uns.json()
    d_kts = r_kts.json()
    assert d_uns["count"] >= 1500
    assert len(d_uns["top_recommendations"]) == 5
    # Top recommendation should shift geographically when anchor shifts from east (UNS) to west (Kartasura)
    assert d_uns["top_recommendations"][0]["lon"] > d_kts["top_recommendations"][0]["lon"]


def test_inspect_additive_factor_invariant_and_alternatives():
    grid = client.get("/api/v1/hexgrid?profile=keluarga_muda&anchor_lat=-7.5695&anchor_lon=110.8286").json()
    sample_id = grid["cells"][0]["h3_id"]

    ri = client.get(f"/api/v1/inspect/{sample_id}?profile=keluarga_muda&anchor_lat=-7.5695&anchor_lon=110.8286")
    assert ri.status_code == 200
    insp = ri.json()

    contrib_sum = sum(c["contribution"] for c in insp["factor_contributions"])
    reconstructed = insp["base_score"] + contrib_sum
    assert abs(reconstructed - insp["fit_score"]) <= 0.25, (
        f"Additive invariant failed: {insp['base_score']} + {contrib_sum} = {reconstructed} vs {insp['fit_score']}"
    )
    assert len(insp["survey_checklist"]) >= 2

    ralt = client.post(
        "/api/v1/alternatives",
        json={
            "h3_id": sample_id,
            "profile": "keluarga_muda",
            "anchor_lat": -7.5695,
            "anchor_lon": 110.8286,
            "max_shift_meters": 1500,
        },
    )
    assert ralt.status_code == 200
    alt = ralt.json()
    assert alt["recommended_shift"]["fit_score"] >= alt["origin"]["fit_score"] - 0.1
