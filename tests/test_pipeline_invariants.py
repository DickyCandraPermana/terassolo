"""Data integrity & clustering invariant checks for TerasSolo DuckDB."""

from pathlib import Path
import duckdb

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "processed" / "terassolo.duckdb"


def test_soloraya_coverage_and_west_strip():
    assert DB_PATH.exists(), "terassolo.duckdb missing"
    con = duckdb.connect(str(DB_PATH), read_only=True)

    total = con.execute("SELECT COUNT(*) FROM h3_cells").fetchone()[0]
    kota = con.execute("SELECT COUNT(*) FROM h3_cells WHERE region_type = 'kota'").fetchone()[0]
    penyangga = con.execute("SELECT COUNT(*) FROM h3_cells WHERE region_type = 'penyangga'").fetchone()[0]
    west = con.execute("SELECT COUNT(*) FROM h3_cells WHERE lon < 110.75").fetchone()[0]

    assert total >= 1500, f"Expected >= 1,500 active Solo Raya cells, got {total}"
    assert 400 <= kota <= 550, f"Unexpected Kota Surakarta cell count: {kota}"
    assert penyangga >= 1000, f"Expected >= 1,000 penyangga cells, got {penyangga}"
    assert west >= 50, f"Expected west strip cells (Kartasura/Colomadu Barat), got {west}"

    null_cnt = con.execute(
        """
        SELECT COUNT(*) FROM h3_cells
        WHERE h3_id IS NULL OR zone_name IS NULL OR kabupaten_kota IS NULL
           OR flood_risk_level IS NULL OR cost_tier IS NULL OR archetype_label IS NULL
        """
    ).fetchone()[0]
    assert null_cnt == 0
    con.close()


def test_kmeans_archetypes_and_auxiliary_tables():
    con = duckdb.connect(str(DB_PATH), read_only=True)
    clusters = con.execute(
        "SELECT archetype_id, cell_count, silhouette_score, davies_bouldin_score FROM cluster_metrics ORDER BY archetype_id"
    ).fetchall()
    assert len(clusters) == 5
    assert all(c[1] > 0 for c in clusters)
    assert clusters[0][2] > 0.10, f"Silhouette too low: {clusters[0][2]}"

    anchors = con.execute("SELECT COUNT(*) FROM anchor_presets").fetchone()[0]
    bottlenecks = con.execute("SELECT COUNT(*) FROM bottleneck_points").fetchone()[0]
    pois = con.execute("SELECT COUNT(*) FROM poi_entities").fetchone()[0]
    orphan_anchors = con.execute(
        "SELECT COUNT(*) FROM anchor_presets a LEFT JOIN h3_cells c ON a.h3_id = c.h3_id WHERE c.h3_id IS NULL"
    ).fetchone()[0]
    orphan_pois = con.execute(
        "SELECT COUNT(*) FROM poi_entities p LEFT JOIN h3_cells c ON p.h3_id = c.h3_id WHERE c.h3_id IS NULL"
    ).fetchone()[0]
    assert anchors >= 8
    assert bottlenecks >= 5
    assert pois >= 15000
    assert orphan_anchors == 0, f"Found {orphan_anchors} anchor_presets pointing outside h3_cells"
    assert orphan_pois == 0, f"Found {orphan_pois} poi_entities pointing outside h3_cells"

    # Solo Raya expanded road corridors invariant
    road_sources = dict(con.execute("SELECT source, COUNT(*) FROM official_roads GROUP BY source").fetchall())
    assert road_sources.get("pemkot_surakarta", 0) >= 800
    assert road_sources.get("osm_soloraya", 0) >= 500
    assert sum(road_sources.values()) >= 1500
    west_roads = con.execute(
        "SELECT COUNT(*) FROM official_roads WHERE source = 'osm_soloraya' AND geom_json LIKE '%110.74%'"
    ).fetchone()[0]
    south_roads = con.execute(
        "SELECT COUNT(*) FROM official_roads WHERE source = 'osm_soloraya' AND geom_json LIKE '%-7.60%'"
    ).fetchone()[0]
    assert west_roads >= 10, "Expected Solo Raya OSM roads extending to Kartasura/Colomadu"
    assert south_roads >= 10, "Expected Solo Raya OSM roads extending to Solo Baru/Baki"
    con.close()
