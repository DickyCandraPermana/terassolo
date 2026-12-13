import { useEffect, useState } from "react";
import { ChevronDown, ChevronUp, Database, Layers, ShieldCheck, X } from "lucide-react";
import { fetchMethodology } from "../lib/api";
import type { MethodologyResponse } from "../types/terassolo";

interface Props {
  open: boolean;
  onClose: () => void;
}

export function MethodologyModal({ open, onClose }: Props) {
  const [data, setData] = useState<MethodologyResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [showTech, setShowTech] = useState(false);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  useEffect(() => {
    if (!open || data) return;
    const ctrl = new AbortController();
    setLoading(true);
    fetchMethodology(ctrl.signal)
      .then(setData)
      .catch(() => {
        /* non-fatal */
      })
      .finally(() => {
        if (!ctrl.signal.aborted) setLoading(false);
      });
    return () => ctrl.abort();
  }, [open, data]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="method-modal-title"
    >
      <div className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-5 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-3 border-b border-slate-200 pb-4 dark:border-slate-800">
          <div>
            <h2
              id="method-modal-title"
              className="text-lg font-extrabold text-slate-900 dark:text-white"
            >
              Sumber Data & Cara Kerja TerasSolo
            </h2>
            <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-400">
              Menggabungkan peta terbuka Solo Raya, jaringan sungai, fasilitas harian, dan tipologi kawasan hunian.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Tutup modal data"
            className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl border border-slate-200 bg-stone-50/70 p-3.5 dark:border-slate-800 dark:bg-slate-950">
            <Database className="h-4 w-4 text-teal-600 dark:text-teal-400" />
            <h3 className="mt-2 text-xs font-bold text-slate-900 dark:text-white">
              Cakupan Solo Raya Nyata
            </h3>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
              {data
                ? `${data.total_cells.toLocaleString("id-ID")} area H3 (${data.kota_cells} di Kota Surakarta dan ${data.penyangga_cells} di penyangga Solo Baru, Colomadu, Kartasura, Palur, Ngemplak) serta ${data.total_pois.toLocaleString("id-ID")} titik fasilitas.`
                : "Memuat ringkasan sel Solo Raya dan titik fasilitas dari DuckDB."}
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-stone-50/70 p-3.5 dark:border-slate-800 dark:bg-slate-950">
            <Layers className="h-4 w-4 text-teal-600 dark:text-teal-400" />
            <h3 className="mt-2 text-xs font-bold text-slate-900 dark:text-white">
              Skor Dinamis ke Titik Tujuan
            </h3>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
              Setiap lokasi dinilai berdasarkan 5 pilar: jarak komuter ke titik tujuanmu, ketenangan & akses mobil, fasilitas harian, keamanan banjir, serta indikasi biaya kawasan.
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-stone-50/70 p-3.5 dark:border-slate-800 dark:bg-slate-950">
            <ShieldCheck className="h-4 w-4 text-teal-600 dark:text-teal-400" />
            <h3 className="mt-2 text-xs font-bold text-slate-900 dark:text-white">
              Saringan Sebelum Survei
            </h3>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
              Indikator banjir memadukan pemetaan kelurahan BPBD Surakarta dan jarak ke koridor sungai utama Solo Raya. Tetap verifikasi langsung saat survei fisik.
            </p>
          </div>
        </div>

        <div className="mt-4 rounded-xl border border-slate-200 dark:border-slate-800">
          <button
            type="button"
            onClick={() => setShowTech((v) => !v)}
            className="flex w-full items-center justify-between px-4 py-3 text-left text-xs font-bold text-slate-800 hover:bg-slate-50 dark:text-slate-200 dark:hover:bg-slate-800/60 transition"
          >
            <span>Detail Teknis & Clustering Tipologi Kawasan (Untuk Analis)</span>
            {showTech ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
          </button>

          {showTech && (
            <div className="border-t border-slate-200 px-4 py-3.5 text-xs dark:border-slate-800">
              {loading && !data ? (
                <p className="text-slate-500">Memuat metrik model...</p>
              ) : data ? (
                <div className="space-y-4">
                  <div className="flex flex-wrap gap-3 text-[11px]">
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      K-Means k=5
                    </span>
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      Silhouette: {data.silhouette_score.toFixed(4)}
                    </span>
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      Davies-Bouldin: {data.davies_bouldin_score.toFixed(4)}
                    </span>
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      Calinski-Harabasz: {data.calinski_harabasz_score.toFixed(1)}
                    </span>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full border-collapse text-left text-[11px]">
                      <thead>
                        <tr className="border-b border-slate-200 text-slate-500 dark:border-slate-800 dark:text-slate-400">
                          <th className="py-1.5 pr-3">Karakter Kawasan</th>
                          <th className="px-2 py-1.5">Sel H3</th>
                          <th className="px-2 py-1.5">Rata-rata Penduduk</th>
                          <th className="px-2 py-1.5">Rumah/Sel</th>
                          <th className="px-2 py-1.5">Indeks Biaya</th>
                          <th className="pl-2 py-1.5">Jarak Pusat</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-slate-800/70">
                        {data.archetypes.map((a) => (
                          <tr key={a.archetype_id}>
                            <td className="py-2 pr-3 font-semibold text-slate-900 dark:text-white">
                              {a.archetype_label}
                            </td>
                            <td className="px-2 py-2 tabular-nums">{a.cell_count}</td>
                            <td className="px-2 py-2 tabular-nums">
                              {Math.round(a.avg_population).toLocaleString("id-ID")}
                            </td>
                            <td className="px-2 py-2 tabular-nums">{a.avg_res_buildings.toFixed(0)}</td>
                            <td className="px-2 py-2 tabular-nums">{a.avg_cost_index.toFixed(1)}</td>
                            <td className="pl-2 py-2 tabular-nums">{a.avg_dist_ppk_km.toFixed(2)} km</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              ) : null}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
