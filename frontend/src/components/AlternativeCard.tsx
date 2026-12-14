import { CheckCircle2, Compass } from "lucide-react";
import { formatIdNumber } from "../config/brand";
import type { AlternativeResponse } from "../types/terassolo";

interface Props {
  alternative: AlternativeResponse;
  onJumpToShift: (h3Id: string) => void;
}

export function AlternativeCard({ alternative, onJumpToShift }: Props) {
  const { origin, recommended_shift, shift_distance_m, fit_gain, flood_risk_reduction, is_already_optimal, top_deltas } =
    alternative;

  if (is_already_optimal) {
    return (
      <div className="rounded-2xl border border-emerald-200 bg-emerald-50/70 p-3.5 text-xs dark:border-emerald-500/30 dark:bg-emerald-500/10">
        <div className="flex items-start gap-2.5">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
          <div>
            <p className="font-bold text-emerald-900 dark:text-emerald-200">
              Titik ini sudah termasuk pilihan terbaik di radius 1,5 km
            </p>
            <p className="mt-1 text-[11px] text-emerald-800/90 dark:text-emerald-300/90">
              Tidak ada area tetangga dalam jarak dekat yang memberi kenaikan skor berarti untuk profil ini.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-teal-200 bg-teal-50/70 p-3.5 dark:border-teal-500/30 dark:bg-teal-950/30">
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2">
          <Compass className="h-4 w-4 shrink-0 text-teal-700 dark:text-teal-300" aria-hidden="true" />
          <div>
            <p className="text-xs font-extrabold text-slate-900 dark:text-white">
              Alternatif Lebih Nyaman ({shift_distance_m.toFixed(0)} m)
            </p>
            <p className="text-[11px] text-slate-600 dark:text-slate-300">
              {recommended_shift.zone_name} ({recommended_shift.kabupaten_kota})
            </p>
          </div>
        </div>
        <span className="rounded-full bg-emerald-600 px-2 py-0.5 text-[11px] font-bold tabular-nums text-white">
          {fit_gain >= 0 ? `+${formatIdNumber(fit_gain)}` : formatIdNumber(fit_gain)} poin
        </span>
      </div>

      <div className="mt-3 grid grid-cols-2 gap-2 text-[11px]">
        <div className="rounded-xl border border-slate-200 bg-white/90 p-2.5 dark:border-slate-800 dark:bg-slate-900/90">
          <div className="text-[10px] font-semibold text-slate-500 dark:text-slate-400">
            Titik Awal
          </div>
          <div className="mt-0.5 font-extrabold tabular-nums text-slate-900 dark:text-white">
            Skor Hunian {origin.fit_score.toFixed(0)}/100
          </div>
          <div className="text-[10px] text-slate-500 dark:text-slate-400">
            Banjir {origin.flood_risk_level} · {origin.cost_tier}
          </div>
        </div>
        <div className="rounded-xl border border-emerald-200 bg-white p-2.5 dark:border-emerald-500/30 dark:bg-slate-900">
          <div className="text-[10px] font-semibold text-emerald-700 dark:text-emerald-300">
            Saran Geser
          </div>
          <div className="mt-0.5 font-extrabold tabular-nums text-emerald-700 dark:text-emerald-300">
            Skor Hunian {recommended_shift.fit_score.toFixed(0)}/100
          </div>
          <div className="text-[10px] text-slate-600 dark:text-slate-300">
            Banjir {recommended_shift.flood_risk_level} · {recommended_shift.cost_tier}
          </div>
        </div>
      </div>

      {flood_risk_reduction > 0 && (
        <p className="mt-2 text-[11px] font-semibold text-emerald-700 dark:text-emerald-300">
          Risiko banjir turun {flood_risk_reduction.toFixed(0)} poin di titik alternatif.
        </p>
      )}

      {top_deltas.length > 0 && (
        <ul className="mt-2.5 space-y-1 text-[11px] text-slate-700 dark:text-slate-300">
          {top_deltas.slice(0, 3).map((d) => (
            <li key={d.pillar} className="flex items-center justify-between gap-2">
              <span className="truncate">{d.label}</span>
              <span
                className={`shrink-0 font-bold tabular-nums ${
                  d.delta_points >= 0
                    ? "text-emerald-700 dark:text-emerald-400"
                    : "text-rose-600 dark:text-rose-400"
                }`}
              >
                {d.delta_points >= 0 ? "+" : ""}
                {formatIdNumber(d.delta_points)}
              </span>
            </li>
          ))}
        </ul>
      )}

      <button
        type="button"
        onClick={() => onJumpToShift(recommended_shift.h3_id)}
        className="mt-3 flex min-h-[44px] md:min-h-[40px] w-full items-center justify-center rounded-xl bg-teal-600 px-3 py-2 text-xs font-bold text-white transition hover:bg-teal-500"
      >
        Lihat Titik Alternatif di Peta
      </button>
    </div>
  );
}
