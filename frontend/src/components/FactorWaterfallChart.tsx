import type { FactorContribution } from "../types/terassolo";
import { formatIdNumber } from "../config/brand";

interface Props {
  baseScore: number;
  fitScore: number;
  contributions: FactorContribution[];
}

export function FactorWaterfallChart({ baseScore, fitScore, contributions }: Props) {
  const maxAbs = Math.max(
    1,
    ...contributions.map((c) => Math.abs(c.contribution))
  );

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-3.5 dark:border-slate-800 dark:bg-slate-900">
      <div className="mb-3 flex items-center justify-between gap-2">
        <div>
          <h3 className="text-xs font-bold text-slate-900 dark:text-white">
            Kenapa Skor Hunian Ini {fitScore.toFixed(0)}/100?
          </h3>
          <p className="text-[11px] text-slate-500 dark:text-slate-400">
            Rincian pengaruh tiap faktor dari nilai dasar {baseScore.toFixed(0)} poin
          </p>
        </div>
        <span className="rounded-lg bg-teal-50 px-2 py-1 text-xs font-extrabold tabular-nums text-teal-700 dark:bg-teal-500/15 dark:text-teal-300">
          {formatIdNumber(fitScore)}
        </span>
      </div>

      <div className="space-y-2.5">
        {contributions.map((c) => {
          const pos = c.contribution >= 0;
          const pctWidth = Math.min(100, Math.max(6, (Math.abs(c.contribution) / maxAbs) * 100));
          return (
            <div key={c.pillar} className="space-y-1">
              <div className="flex items-center justify-between gap-2 text-[11px]">
                <span className="font-semibold text-slate-800 dark:text-slate-200">
                  {c.label}
                </span>
                <span
                  className={`shrink-0 font-bold tabular-nums ${
                    pos
                      ? "text-emerald-600 dark:text-emerald-400"
                      : "text-rose-600 dark:text-rose-400"
                  }`}
                >
                  {pos ? "+" : ""}
                  {formatIdNumber(c.contribution)} poin
                </span>
              </div>
              <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
                <div
                  className={`h-full rounded-full transition-all ${
                    pos ? "bg-emerald-500" : "bg-rose-500"
                  }`}
                  style={{ width: `${pctWidth}%` }}
                />
              </div>
              <div className="flex items-center justify-between text-[10px] text-slate-500 dark:text-slate-400">
                <span>{c.detail}</span>
                <span className="shrink-0 tabular-nums">
                  Bobot {Math.round(c.weight * 100)}%
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
