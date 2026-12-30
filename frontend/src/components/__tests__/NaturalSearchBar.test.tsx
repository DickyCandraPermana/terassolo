import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { NaturalSearchBar } from "../NaturalSearchBar";
import * as api from "../../lib/api";

describe("NaturalSearchBar", () => {
  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("renders example prompts and calls runNlSearch on click", async () => {
    const mockRes = {
      query: "Cari tanah minimal 300 m² di Solo dekat SMA 1",
      parser_mode: "deterministic_fallback",
      parsed: {
        intent: "find_listing",
        property_type: "tanah",
        transaction_type: "jual",
        min_land_area_m2: 300,
        max_price_idr: null,
        price_period: null,
        avoid_flood_high: false,
        region_filter: "kota",
        kabupaten_kota: "Kota Surakarta",
        profile: "keluarga_muda",
        far_from_center_ok: false,
        anchors: [],
        unresolved_anchors: [],
      },
      exact_match: false,
      relaxed_constraints: ["Radius diperluas menjadi 3 km"],
      explanation: "Menampilkan kandidat terdekat dengan syarat dilonggarkan.",
      latency_ms: 42.5,
      total_matches: 1,
      listings: [],
      recommended_zones: [],
    } as never;

    const spy = vi.spyOn(api, "runNlSearch").mockResolvedValue(mockRes);
    const onResult = vi.fn();

    render(<NaturalSearchBar profile="keluarga_muda" onResult={onResult} />);

    const chip = screen.getByText(/Cari tanah minimal 300/i);
    fireEvent.click(chip);

    await waitFor(() => {
      expect(spy).toHaveBeenCalledWith(
        "Cari tanah minimal 300 m² di Solo dekat SMA 1",
        "keluarga_muda",
        8
      );
      expect(onResult).toHaveBeenCalledWith(mockRes);
    });
  });
});
