import { afterEach, describe, expect, it, vi } from "vitest";
import { deleteAdminAnchor, deleteAgentListing, fetchHealth } from "../api";

describe("api client", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("handles HTTP 204 No Content cleanly on deleteAgentListing and deleteAdminAnchor", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(null, { status: 204 })
    );

    await expect(deleteAgentListing("lst-42")).resolves.toBeUndefined();
    await expect(deleteAdminAnchor("anc-7")).resolves.toBeUndefined();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it("parses JSON payload on HTTP 200", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ status: "ok", cells: 2262 }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      })
    );

    const data = await fetchHealth();
    expect(data).toMatchObject({ status: "ok", cells: 2262 });
  });

  it("surfaces FastAPI detail message on non-2xx responses", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ detail: "Akses ditolak" }), {
        status: 403,
        headers: { "Content-Type": "application/json" },
      })
    );

    await expect(deleteAdminAnchor("anc-99")).rejects.toThrow("Akses ditolak");
  });
});
