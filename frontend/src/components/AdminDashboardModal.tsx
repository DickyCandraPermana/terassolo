import { useCallback, useEffect, useState } from "react";
import { Activity, Check, Loader2, MapPin, Pencil, Plus, Trash2, X } from "lucide-react";
import {
  createAdminAnchor,
  deleteAdminAnchor,
  fetchAdminAnchors,
  fetchAdminListings,
  fetchAdminNlHealth,
  moderateAdminListing,
  updateAdminAnchor,
  type AdminNLHealth,
} from "../lib/api";
import { formatRupiahShort } from "../lib/auth";
import type { AnchorLandmarkItem, PropertyListingItem } from "../types/terassolo";

interface Props {
  open: boolean;
  onClose: () => void;
  onChanged?: () => void;
}

export function AdminDashboardModal({ open, onClose, onChanged }: Props) {
  const [tab, setTab] = useState<"moderation" | "anchors" | "nl_health">("moderation");
  const [listings, setListings] = useState<PropertyListingItem[]>([]);
  const [anchors, setAnchors] = useState<AnchorLandmarkItem[]>([]);
  const [nlHealth, setNlHealth] = useState<AdminNLHealth | null>(null);
  const [editingAnchorId, setEditingAnchorId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [slug, setSlug] = useState("");
  const [name, setName] = useState("");
  const [aliases, setAliases] = useState("");
  const [category, setCategory] = useState("Sekolah");
  const [kabupaten, setKabupaten] = useState("Kota Surakarta");
  const [lat, setLat] = useState("-7.5600");
  const [lon, setLon] = useState("110.8200");

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [ls, an, nh] = await Promise.all([
        fetchAdminListings(),
        fetchAdminAnchors(),
        fetchAdminNlHealth().catch(() => null),
      ]);
      setListings(ls);
      setAnchors(an);
      setNlHealth(nh);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memuat data admin.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (open) void loadAll();
  }, [open, loadAll]);

  if (!open) return null;

  const pendingCount = listings.filter((l) => l.moderation_status === "pending").length;

  const handleModerate = async (id: string, status: "approved" | "rejected") => {
    try {
      await moderateAdminListing(
        id,
        status,
        status === "approved" ? "Diverifikasi admin TerasSolo" : "Ditolak pada kurasi"
      );
      await loadAll();
      onChanged?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memoderasi listing.");
    }
  };

  const startEditAnchor = (a: AnchorLandmarkItem) => {
    setEditingAnchorId(a.id);
    setSlug(a.slug);
    setName(a.name);
    setAliases(a.aliases.join(", "));
    setCategory(a.category);
    setKabupaten(a.kabupaten_kota);
    setLat(String(a.lat));
    setLon(String(a.lon));
  };

  const resetAnchorForm = () => {
    setEditingAnchorId(null);
    setSlug("");
    setName("");
    setAliases("");
    setCategory("Sekolah");
    setKabupaten("Kota Surakarta");
    setLat("-7.5600");
    setLon("110.8200");
  };

  const handleCreateAnchor = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const aliasList = aliases
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      if (editingAnchorId) {
        await updateAdminAnchor(editingAnchorId, {
          name: name.trim(),
          aliases: aliasList,
          category,
          sublabel: kabupaten,
          kabupaten_kota: kabupaten,
          lat: Number(lat),
          lon: Number(lon),
          is_verified: true,
        });
      } else {
        await createAdminAnchor({
          slug: slug.trim().toLowerCase(),
          name: name.trim(),
          aliases: aliasList,
          category,
          sublabel: kabupaten,
          kabupaten_kota: kabupaten,
          lat: Number(lat),
          lon: Number(lon),
          is_verified: true,
        });
      }
      resetAnchorForm();
      await loadAll();
      onChanged?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menyimpan landmark.");
    }
  };

  const handleDeleteAnchor = async (id: string) => {
    try {
      await deleteAdminAnchor(id);
      await loadAll();
      onChanged?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menghapus landmark.");
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4"
      role="dialog"
      aria-modal="true"
    >
      <div className="flex max-h-[88vh] w-full max-w-4xl flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-center justify-between border-b border-slate-200 px-5 py-3.5 dark:border-slate-800">
          <div>
            <h2 className="text-base font-extrabold text-slate-900 dark:text-white">
              Panel Admin Kurasi TerasSolo
            </h2>
            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              Moderasi listing agen ({pendingCount} menunggu) dan kurasi landmark acuan pencarian.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Tutup panel admin"
            className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-500 hover:bg-slate-100 dark:border-slate-700"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="flex gap-1 border-b border-slate-200 bg-stone-50 px-5 py-2 dark:border-slate-800 dark:bg-slate-950">
          <button
            type="button"
            onClick={() => setTab("moderation")}
            className={`min-h-[34px] rounded-lg px-3 text-xs font-bold ${
              tab === "moderation"
                ? "bg-teal-600 text-white"
                : "text-slate-600 hover:bg-white dark:text-slate-300"
            }`}
          >
            Moderasi Listing ({pendingCount} pending)
          </button>
          <button
            type="button"
            onClick={() => setTab("anchors")}
            className={`min-h-[34px] rounded-lg px-3 text-xs font-bold ${
              tab === "anchors"
                ? "bg-teal-600 text-white"
                : "text-slate-600 hover:bg-white dark:text-slate-300"
            }`}
          >
            Landmark Terkurasi ({anchors.length})
          </button>
          <button
            type="button"
            onClick={() => setTab("nl_health")}
            className={`flex min-h-[34px] items-center gap-1.5 rounded-lg px-3 text-xs font-bold ${
              tab === "nl_health"
                ? "bg-teal-600 text-white"
                : "text-slate-600 hover:bg-white dark:text-slate-300"
            }`}
          >
            <Activity className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Kesehatan NL Query</span>
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-5">
          {error && (
            <div className="mb-3 rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
              {error}
            </div>
          )}

          {loading ? (
            <div className="flex justify-center py-12">
              <Loader2 className="h-6 w-6 animate-spin text-teal-600" aria-hidden="true" />
            </div>
          ) : tab === "moderation" ? (
            <div className="space-y-2">
              {listings.slice(0, 40).map((item) => (
                <div
                  key={item.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-stone-50 p-3 text-xs dark:border-slate-800 dark:bg-slate-950"
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                          item.moderation_status === "approved"
                            ? "bg-emerald-100 text-emerald-800"
                            : item.moderation_status === "pending"
                            ? "bg-amber-100 text-amber-800"
                            : "bg-rose-100 text-rose-800"
                        }`}
                      >
                        {item.moderation_status}
                      </span>
                      <span className="truncate font-bold text-slate-900 dark:text-white">
                        {item.title}
                      </span>
                    </div>
                    <p className="mt-0.5 text-[10px] text-slate-500">
                      Agen: {item.agent_name} ({item.agency_name || "-"}) ·{" "}
                      {formatRupiahShort(item.price_idr, item.price_period)} · {item.kabupaten_kota}
                    </p>
                  </div>
                  <div className="flex items-center gap-1.5">
                    {item.moderation_status !== "approved" && (
                      <button
                        type="button"
                        onClick={() => void handleModerate(item.id, "approved")}
                        className="flex min-h-[32px] items-center gap-1 rounded-lg bg-emerald-600 px-2.5 text-[11px] font-bold text-white hover:bg-emerald-500"
                      >
                        <Check className="h-3 w-3" aria-hidden="true" />
                        <span>Setujui</span>
                      </button>
                    )}
                    {item.moderation_status !== "rejected" && (
                      <button
                        type="button"
                        onClick={() => void handleModerate(item.id, "rejected")}
                        className="flex min-h-[32px] items-center gap-1 rounded-lg border border-rose-200 bg-rose-50 px-2.5 text-[11px] font-bold text-rose-700 hover:bg-rose-100"
                      >
                        <span>Tolak</span>
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : tab === "nl_health" ? (
            <div className="space-y-4">
              <div className="grid gap-3 sm:grid-cols-4">
                <div className="rounded-2xl border border-slate-200 bg-stone-50 p-4 dark:border-slate-800 dark:bg-slate-950">
                  <div className="text-[11px] font-bold text-slate-500">Total Kueri NL</div>
                  <div className="mt-1 font-mono text-2xl font-extrabold text-slate-900 dark:text-white">
                    {nlHealth?.total_queries ?? 0}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-stone-50 p-4 dark:border-slate-800 dark:bg-slate-950">
                  <div className="text-[11px] font-bold text-slate-500">LLM Structured</div>
                  <div className="mt-1 font-mono text-2xl font-extrabold text-emerald-700 dark:text-emerald-400">
                    {nlHealth?.llm_structured_count ?? 0}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-stone-50 p-4 dark:border-slate-800 dark:bg-slate-950">
                  <div className="text-[11px] font-bold text-slate-500">Fallback Deterministik</div>
                  <div className="mt-1 font-mono text-2xl font-extrabold text-amber-700 dark:text-amber-400">
                    {nlHealth?.deterministic_fallback_count ?? 0} ({nlHealth?.fallback_rate_pct ?? 0}%)
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-stone-50 p-4 dark:border-slate-800 dark:bg-slate-950">
                  <div className="text-[11px] font-bold text-slate-500">Rata-rata Latensi</div>
                  <div className="mt-1 font-mono text-2xl font-extrabold text-teal-700 dark:text-teal-300">
                    {(nlHealth?.avg_latency_ms ?? 0).toFixed(1)} ms
                  </div>
                </div>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Total kueri dengan pelonggaran syarat (*Constraint Relaxation*):{" "}
                <strong className="font-mono text-slate-900 dark:text-white">
                  {nlHealth?.relaxed_count ?? 0}
                </strong>
                . Seluruh log tersimpan pada tabel <code>nl_query_logs</code>.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <form
                onSubmit={handleCreateAnchor}
                className="grid gap-2.5 rounded-2xl border border-teal-200 bg-teal-50/40 p-3.5 sm:grid-cols-4 dark:border-teal-500/30 dark:bg-slate-950"
              >
                <input
                  type="text"
                  required
                  disabled={Boolean(editingAnchorId)}
                  value={slug}
                  onChange={(e) => setSlug(e.target.value)}
                  placeholder="slug (mis. sman-2-solo)"
                  className="min-h-[36px] rounded-xl border border-slate-200 bg-white px-2.5 text-xs disabled:opacity-60 dark:border-slate-700 dark:bg-slate-900"
                />
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Nama resmi landmark"
                  className="min-h-[36px] rounded-xl border border-slate-200 bg-white px-2.5 text-xs sm:col-span-2 dark:border-slate-700 dark:bg-slate-900"
                />
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="min-h-[36px] rounded-xl border border-slate-200 bg-white px-2.5 text-xs dark:border-slate-700 dark:bg-slate-900"
                >
                  <option value="Sekolah">Sekolah</option>
                  <option value="Kampus">Kampus</option>
                  <option value="Kesehatan">Kesehatan</option>
                  <option value="Transportasi">Transportasi</option>
                  <option value="Kawasan">Kawasan</option>
                </select>
                <input
                  type="text"
                  value={aliases}
                  onChange={(e) => setAliases(e.target.value)}
                  placeholder="Alias pisah koma (SMA 2, Smada)"
                  className="min-h-[36px] rounded-xl border border-slate-200 bg-white px-2.5 text-xs sm:col-span-2 dark:border-slate-700 dark:bg-slate-900"
                />
                <input
                  type="text"
                  required
                  value={lat}
                  onChange={(e) => setLat(e.target.value)}
                  placeholder="Lat"
                  className="min-h-[36px] rounded-xl border border-slate-200 bg-white px-2.5 font-mono text-xs dark:border-slate-700 dark:bg-slate-900"
                />
                <div className="flex gap-1.5">
                  <input
                    type="text"
                    required
                    value={lon}
                    onChange={(e) => setLon(e.target.value)}
                    placeholder="Lon"
                    className="min-h-[36px] w-full rounded-xl border border-slate-200 bg-white px-2.5 font-mono text-xs dark:border-slate-700 dark:bg-slate-900"
                  />
                  <button
                    type="submit"
                    className="flex min-h-[36px] shrink-0 items-center gap-1 rounded-xl bg-teal-600 px-3 text-xs font-bold text-white"
                    title={editingAnchorId ? "Simpan perubahan anchor" : "Tambah anchor"}
                  >
                    {editingAnchorId ? (
                      <Check className="h-3.5 w-3.5" aria-hidden="true" />
                    ) : (
                      <Plus className="h-3.5 w-3.5" aria-hidden="true" />
                    )}
                  </button>
                  {editingAnchorId && (
                    <button
                      type="button"
                      onClick={resetAnchorForm}
                      className="flex min-h-[36px] shrink-0 items-center rounded-xl border border-slate-300 bg-white px-2.5 text-xs font-bold text-slate-600 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300"
                    >
                      Batal
                    </button>
                  )}
                </div>
                <select
                  value={kabupaten}
                  onChange={(e) => setKabupaten(e.target.value)}
                  className="min-h-[36px] rounded-xl border border-slate-200 bg-white px-2.5 text-xs sm:col-span-2 dark:border-slate-700 dark:bg-slate-900"
                >
                  <option value="Kota Surakarta">Kota Surakarta</option>
                  <option value="Kab. Sukoharjo">Kab. Sukoharjo</option>
                  <option value="Kab. Karanganyar">Kab. Karanganyar</option>
                  <option value="Kab. Boyolali">Kab. Boyolali</option>
                </select>
              </form>

              <div className="grid gap-2 sm:grid-cols-2">
                {anchors.map((a) => (
                  <div
                    key={a.id}
                    className="flex items-start justify-between gap-2 rounded-xl border border-slate-200 bg-stone-50 p-3 text-xs dark:border-slate-800 dark:bg-slate-950"
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-1.5 font-bold text-slate-900 dark:text-white">
                        <MapPin className="h-3.5 w-3.5 text-teal-600" aria-hidden="true" />
                        <span className="truncate">{a.name}</span>
                      </div>
                      <p className="mt-0.5 text-[10px] text-slate-500">
                        {a.category} · {a.kabupaten_kota} · Alias: {a.aliases.join(", ") || "-"}
                      </p>
                    </div>
                    <div className="flex shrink-0 items-center gap-1">
                      <button
                        type="button"
                        onClick={() => startEditAnchor(a)}
                        aria-label={`Sunting ${a.name}`}
                        className="rounded-lg p-1 text-slate-400 hover:bg-teal-50 hover:text-teal-700"
                      >
                        <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
                      </button>
                      <button
                        type="button"
                        onClick={() => void handleDeleteAnchor(a.id)}
                        aria-label={`Hapus ${a.name}`}
                        className="rounded-lg p-1 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                      >
                        <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
