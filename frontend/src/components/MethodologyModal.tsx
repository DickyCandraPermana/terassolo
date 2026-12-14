import { useEffect, useState } from "react";
import { ChevronDown, ChevronUp, Database, Layers, ShieldCheck, X } from "lucide-react";
import { formatIdNumber } from "../config/brand";
import { fetchMethodology } from "../lib/api";
import type { MethodologyResponse } from "../types/terassolo";

interface Props {
  open: boolean;
  onClose: () => void;
}

export function MethodologyModal({ open, onClose }: Props) {
  const [data, setData] = useState<MethodologyResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [showTech, setShowTech] = useState(false);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const loadMethodology = (signal?: AbortSignal) => {
    setLoading(true);
    setErrorMsg(null);
    fetchMethodology(signal)
      .then(setData)
      .catch((err) => {
        if (!(err instanceof DOMException && err.name === "AbortError")) {
          setErrorMsg("Gagal memuat ringkasan data teknis.");
        }
      })
      .finally(() => {
        if (!signal?.aborted) setLoading(false);
      });
  };

  useEffect(() => {
    if (!open || data) return;
    const ctrl = new AbortController();
    loadMethodology(ctrl.signal);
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
              Sumber Data &amp; Cara Kerja TerasSolo
            </h2>
            <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-400">
              Menggabungkan peta terbuka Solo Raya, jalur sungai, fasilitas harian, serta pola lingkungan hunian.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Tutup modal data"
            className="flex h-11 w-11 md:h-9 md:w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl border border-slate-200 bg-stone-50/70 p-3.5 dark:border-slate-800 dark:bg-slate-950">
            <Database className="h-4 w-4 text-teal-600 dark:text-teal-400" aria-hidden="true" />
            <h3 className="mt-2 text-xs font-bold text-slate-900 dark:text-white">
              Cakupan Solo Raya Nyata
            </h3>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
              {data
                ? `${data.total_cells.toLocaleString("id-ID")} zona di Solo Raya (${data.kota_cells} di Kota Surakarta dan ${data.penyangga_cells.toLocaleString("id-ID")} di wilayah penyangga) beserta ${data.total_pois.toLocaleString("id-ID")} titik fasilitas.`
                : "Memuat ringkasan cakupan zona dan titik fasilitas Solo Raya."}
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-stone-50/70 p-3.5 dark:border-slate-800 dark:bg-slate-950">
            <Layers className="h-4 w-4 text-teal-600 dark:text-teal-400" aria-hidden="true" />
            <h3 className="mt-2 text-xs font-bold text-slate-900 dark:text-white">
              Skor Dinamis hingga 4 Titik Tujuan
            </h3>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
              Tiap zona dinilai seimbang dari satu hingga empat titik tujuanmu, koridor jalan Solo Raya (Pemkot Surakarta dan OpenStreetMap), ketenangan, fasilitas, banjir, serta indikasi biaya kawasan.
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-stone-50/70 p-3.5 dark:border-slate-800 dark:bg-slate-950">
            <ShieldCheck className="h-4 w-4 text-teal-600 dark:text-teal-400" aria-hidden="true" />
            <h3 className="mt-2 text-xs font-bold text-slate-900 dark:text-white">
              Saringan Sebelum Survei
            </h3>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
              Indikator banjir memadukan data kelurahan rawan BPBD Surakarta dengan jarak ke sungai utama. Kondisi drainase tetap perlu dicek saat survei.
            </p>
          </div>
        </div>

        <div className="mt-4 rounded-xl border border-slate-200 dark:border-slate-800">
          <button
            type="button"
            onClick={() => setShowTech((v) => !v)}
            className="flex min-h-[44px] w-full items-center justify-between px-4 py-3 text-left text-xs font-bold text-slate-800 hover:bg-slate-50 dark:text-slate-200 dark:hover:bg-slate-800/60 transition"
          >
            <span>Detail Teknis &amp; Pengelompokan Kawasan (Untuk Analis)</span>
            {showTech ? <ChevronUp className="h-4 w-4" aria-hidden="true" /> : <ChevronDown className="h-4 w-4" aria-hidden="true" />}
          </button>

          {showTech && (
            <div className="border-t border-slate-200 px-4 py-3.5 text-xs dark:border-slate-800">
              {loading && !data ? (
                <p className="text-slate-500">Memuat metrik pengelompokan kawasan...</p>
              ) : errorMsg ? (
                <div className="flex items-center justify-between gap-2 text-rose-600 dark:text-rose-400">
                  <span>{errorMsg}</span>
                  <button
                    type="button"
                    onClick={() => loadMethodology()}
                    className="rounded-lg bg-rose-50 px-2.5 py-1 text-[11px] font-bold text-rose-700 dark:bg-rose-500/15 dark:text-rose-300"
                  >
                    Coba Lagi
                  </button>
                </div>
              ) : data ? (
                <div className="space-y-4">
                  <div className="flex flex-wrap gap-3 text-[11px]">
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      K-Means k=5 (H3 Res-9)
                    </span>
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      Silhouette: {formatIdNumber(data.silhouette_score, 4)}
                    </span>
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      Davies-Bouldin: {formatIdNumber(data.davies_bouldin_score, 4)}
                    </span>
                    <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono dark:bg-slate-800">
                      Calinski-Harabasz: {formatIdNumber(data.calinski_harabasz_score, 1)}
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
                            <td className="px-2 py-2 tabular-nums">{formatIdNumber(a.avg_cost_index)}</td>
                            <td className="pl-2 py-2 tabular-nums">{formatIdNumber(a.avg_dist_ppk_km, 2)} km</td>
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
