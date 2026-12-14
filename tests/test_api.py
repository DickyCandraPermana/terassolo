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


def test_soloraya_roads_endpoint():
    r = client.get("/api/v1/roads?tier=major")
    assert r.status_code == 200
    data = r.json()
    assert data["count"] >= 1000
    features = data["geojson"]["features"]
    assert len(features) == data["count"]
    sources = {f["properties"].get("source") for f in features}
    assert "pemkot_surakarta" in sources
    assert "osm_soloraya" in sources


def test_multi_anchor_scoring_and_validation():
    import json

    two_anchors = [
        {"label": "UNS Kentingan", "lat": -7.5588, "lon": 110.8565},
        {"label": "Tugu Kartasura", "lat": -7.5553, "lon": 110.7410},
    ]
    rg = client.get(
        "/api/v1/hexgrid",
        params={"profile": "pekerja_muda", "anchors": json.dumps(two_anchors)},
    )
    assert rg.status_code == 200
    grid = rg.json()
    assert len(grid["anchors"]) == 2
    assert len(grid["top_recommendations"]) == 5
    top_lon = grid["top_recommendations"][0]["lon"]
    assert 110.75 < top_lon < 110.85, f"Expected balanced midpoint between anchors, got lon={top_lon}"

    sample_id = grid["top_recommendations"][0]["h3_id"]
    ri = client.get(
        f"/api/v1/inspect/{sample_id}",
        params={"profile": "keluarga_muda", "anchors": json.dumps(two_anchors)},
    )
    assert ri.status_code == 200
    insp = ri.json()
    assert len(insp["anchor_distances"]) == 2
    contrib_sum = sum(c["contribution"] for c in insp["factor_contributions"])
    assert abs(insp["base_score"] + contrib_sum - insp["fit_score"]) <= 0.25

    ralt = client.post(
        "/api/v1/alternatives",
        json={
            "h3_id": sample_id,
            "profile": "keluarga_muda",
            "anchors": two_anchors,
            "max_shift_meters": 1500,
        },
    )
    assert ralt.status_code == 200

    too_many = two_anchors * 3  # 6 anchors > max 4
    r_bad = client.get(
        "/api/v1/hexgrid",
        params={"profile": "keluarga_muda", "anchors": json.dumps(too_many)},
    )
    assert r_bad.status_code == 422

    r_malformed = client.get("/api/v1/hexgrid?anchors={not-json")
    assert r_malformed.status_code == 422
