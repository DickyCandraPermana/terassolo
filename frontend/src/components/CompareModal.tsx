import { useEffect, useState } from "react";
import { Check, Copy, MapPin, Trash2, X } from "lucide-react";
import {
  buildCompareWhatsappSummary,
  formatFloodBadge,
  formatIdNumber,
  PROFILE_UI,
} from "../config/brand";
import type { AnchorPoint, InspectResponse } from "../types/terassolo";

interface Props {
  open: boolean;
  items: InspectResponse[];
  anchors: AnchorPoint[];
  onClose: () => void;
  onFocusCell: (h3Id: string) => void;
  onRemoveItem: (h3Id: string) => void;
}

export function CompareModal({
  open,
  items,
  anchors,
  onClose,
  onFocusCell,
  onRemoveItem,
}: Props) {
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  const bestFit = Math.max(...items.map((i) => i.fit_score), -1);
  const minDist = Math.min(...items.map((i) => i.anchor_distance_km), Infinity);
  const minFlood = Math.min(...items.map((i) => i.flood_risk_score), Infinity);
  const minCost = Math.min(...items.map((i) => i.cost_index), Infinity);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(buildCompareWhatsappSummary(items, anchors));
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      /* ignore clipboard denial */
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="compare-modal-title"
    >
      <div className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-5 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-3 border-b border-slate-200 pb-4 dark:border-slate-800">
          <div>
            <h2
              id="compare-modal-title"
              className="text-lg font-extrabold text-slate-900 dark:text-white"
            >
              Perbandingan Calon Zona Hunian ({items.length})
            </h2>
            <p className="mt-0.5 text-xs text-slate-600 dark:text-slate-400">
              {anchors.length > 1
                ? `Rata-rata jarak ke ${anchors.length} tujuan: ${anchors.map((a) => a.label).join(" + ")}`
                : anchors.length === 1
                ? `Dihitung menuju titik tujuan: ${anchors[0].label}`
                : "Dihitung dari pusat Kota Solo. Nilai terbaik tiap baris disorot hijau."}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleCopy}
              disabled={items.length === 0}
              className="flex min-h-[44px] md:min-h-[38px] items-center gap-1.5 rounded-xl bg-teal-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-teal-500 disabled:opacity-50 transition"
            >
              {copied ? <Check className="h-3.5 w-3.5" aria-hidden="true" /> : <Copy className="h-3.5 w-3.5" aria-hidden="true" />}
              <span>{copied ? "Tersalin" : "Salin Ringkasan WA"}</span>
            </button>
            <button
              type="button"
              onClick={onClose}
              aria-label="Tutup perbandingan"
              className="flex h-11 w-11 md:h-9 md:w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          </div>
        </div>

        {items.length === 0 ? (
          <div className="py-12 text-center text-xs text-slate-500 dark:text-slate-400">
            Belum ada lokasi yang disimpan. Klik area di peta lalu tekan tombol Bandingkan.
          </div>
        ) : (
          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[600px] border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 dark:border-slate-800">
                  <th className="py-2.5 pr-4 font-semibold text-slate-500 dark:text-slate-400">
                    Kriteria
                  </th>
                  {items.map((item) => (
                    <th key={item.h3_id} className="px-3 py-2.5 align-top">
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <div className="text-sm font-extrabold text-slate-900 dark:text-white">
                            {item.zone_name}
                          </div>
                          <div className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
                            {item.kelurahan_name ? `${item.kelurahan_name}, ` : ""}
                            {item.kabupaten_kota}
                          </div>
                          <span className="mt-1 inline-block rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                            {PROFILE_UI[item.profile].label}
                          </span>
                        </div>
                        <button
                          type="button"
                          onClick={() => onRemoveItem(item.h3_id)}
                          aria-label={`Hapus ${item.zone_name}`}
                          className="rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-600 dark:hover:bg-rose-500/15"
                        >
                          <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                        </button>
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
                <tr>
                  <td className="py-2.5 pr-4 font-medium text-slate-600 dark:text-slate-300">
                    Skor Hunian
                  </td>
                  {items.map((item) => (
                    <td key={item.h3_id} className="px-3 py-2.5 tabular-nums">
                      <span
                        className={`text-sm font-extrabold ${
                          item.fit_score === bestFit
                            ? "text-emerald-600 dark:text-emerald-400"
                            : "text-slate-900 dark:text-white"
                        }`}
                      >
                        {item.fit_score.toFixed(0)}/100
                      </span>
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2.5 pr-4 font-medium text-slate-600 dark:text-slate-300">
                    Karakter Lingkungan
                  </td>
                  {items.map((item) => (
                    <td key={item.h3_id} className="px-3 py-2.5 font-semibold text-slate-800 dark:text-slate-200">
                      {item.archetype_label}
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2.5 pr-4 font-medium text-slate-600 dark:text-slate-300">
                    {anchors.length > 1 ? "Rata-rata Jarak & Komuter" : "Jarak & Estimasi Komuter"}
                  </td>
                  {items.map((item) => (
                    <td
                      key={item.h3_id}
                      className={`px-3 py-2.5 tabular-nums font-semibold ${
                        item.anchor_distance_km === minDist
                          ? "text-emerald-600 dark:text-emerald-400"
                          : "text-slate-800 dark:text-slate-200"
                      }`}
                    >
                      {formatIdNumber(item.anchor_distance_km)} km (~{item.est_commute_min.toFixed(0)} mnt)
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2.5 pr-4 font-medium text-slate-600 dark:text-slate-300">
                    Kewaspadaan Banjir
                  </td>
                  {items.map((item) => {
                    const fb = formatFloodBadge(item.flood_risk_level);
                    return (
                      <td
                        key={item.h3_id}
                        className={`px-3 py-2.5 font-semibold ${
                          item.flood_risk_score === minFlood
                            ? "text-emerald-600 dark:text-emerald-400"
                            : "text-slate-800 dark:text-slate-200"
                        }`}
                      >
                        {fb.label} ({Math.round(item.dist_river_m)} m ke sungai)
                      </td>
                    );
                  })}
                </tr>
                <tr>
                  <td className="py-2.5 pr-4 font-medium text-slate-600 dark:text-slate-300">
                    Indikasi Biaya Kawasan
                  </td>
                  {items.map((item) => (
                    <td
                      key={item.h3_id}
                      className={`px-3 py-2.5 font-semibold ${
                        item.cost_index === minCost
                          ? "text-emerald-600 dark:text-emerald-400"
                          : "text-slate-800 dark:text-slate-200"
                      }`}
                    >
                      {item.cost_tier} ({item.cost_index.toFixed(0)}/100)
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2.5 pr-4 font-medium text-slate-600 dark:text-slate-300">
                    Akses Jalan & BST
                  </td>
                  {items.map((item) => (
                    <td key={item.h3_id} className="px-3 py-2.5 tabular-nums text-slate-700 dark:text-slate-300">
                      Jalan {item.road_access_score.toFixed(0)}/100 · {item.bst_stops_500m} halte BST
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-2.5 pr-4 font-medium text-slate-600 dark:text-slate-300">
                    Fasilitas (1 km)
                  </td>
                  {items.map((item) => (
                    <td key={item.h3_id} className="px-3 py-2.5 tabular-nums text-slate-700 dark:text-slate-300">
                      {item.health_1km} faskes · {item.edu_1km} sekolah · {item.retail_1km} belanja
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-3 pr-4" />
                  {items.map((item) => (
                    <td key={item.h3_id} className="px-3 py-3">
                      <button
                        type="button"
                        onClick={() => {
                          onFocusCell(item.h3_id);
                          onClose();
                        }}
                        className="flex min-h-[44px] md:min-h-[36px] items-center gap-1.5 rounded-xl border border-teal-200 bg-teal-50 px-3 py-1.5 text-xs font-bold text-teal-700 hover:bg-teal-100 dark:border-teal-500/30 dark:bg-teal-500/15 dark:text-teal-300"
                      >
                        <MapPin className="h-3.5 w-3.5" aria-hidden="true" />
                        <span>Fokus di Peta</span>
                      </button>
                    </td>
                  ))}
                </tr>
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
