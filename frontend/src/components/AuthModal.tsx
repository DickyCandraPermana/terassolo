import { useState } from "react";
import { Loader2, LogIn, ShieldCheck, UserPlus, X } from "lucide-react";
import { loginAccount, registerAccount } from "../lib/api";
import { saveAuthSession } from "../lib/auth";
import type { UserInfo } from "../types/terassolo";

interface Props {
  open: boolean;
  onClose: () => void;
  onAuthenticated: (user: UserInfo) => void;
}

const SHOW_DEMO_ACCOUNTS =
  import.meta.env.DEV || import.meta.env.VITE_ENABLE_DEMO_ACCOUNTS === "true";

const DEMO_ACCOUNTS: { label: string; role: string; email: string; password: string }[] = [
  { label: "Pendatang", role: "user", email: "pendatang@terassolo.local", password: "UserDemo2026!" },
  { label: "Agen Solo", role: "agent", email: "agen.solo@terassolo.local", password: "AgenDemo2026!" },
  { label: "Admin Kurasi", role: "admin", email: "admin@terassolo.local", password: "AdminDemo2026!" },
];

export function AuthModal({ open, onClose, onAuthenticated }: Props) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [role, setRole] = useState<"user" | "agent">("user");
  const [phone, setPhone] = useState("");
  const [agencyName, setAgencyName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!open) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const res =
        mode === "login"
          ? await loginAccount(email, password)
          : await registerAccount({
              email,
              password,
              full_name: fullName,
              role,
              phone,
              agency_name: agencyName,
            });
      saveAuthSession(res.access_token, res.user);
      onAuthenticated(res.user);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Autentikasi gagal.");
    } finally {
      setLoading(false);
    }
  };

  const handleDemoLogin = async (demoEmail: string, demoPassword: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await loginAccount(demoEmail, demoPassword);
      saveAuthSession(res.access_token, res.user);
      onAuthenticated(res.user);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal masuk akun demo.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/50 p-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="auth-modal-title"
    >
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-5 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 id="auth-modal-title" className="text-base font-extrabold text-slate-900 dark:text-white">
              {mode === "login" ? "Masuk ke TerasSolo" : "Daftar Akun TerasSolo"}
            </h2>
            <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
              Akses fitur peran User, Agen Properti, atau Admin Kurasi.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Tutup dialog akun"
            className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-500 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="mt-4 grid grid-cols-2 gap-1 rounded-xl bg-stone-100 p-1 dark:bg-slate-950">
          <button
            type="button"
            onClick={() => {
              setMode("login");
              setError(null);
            }}
            className={`min-h-[36px] rounded-lg text-xs font-bold transition ${
              mode === "login"
                ? "bg-white text-slate-900 shadow-xs dark:bg-slate-800 dark:text-white"
                : "text-slate-600 dark:text-slate-400"
            }`}
          >
            Masuk
          </button>
          <button
            type="button"
            onClick={() => {
              setMode("register");
              setError(null);
            }}
            className={`min-h-[36px] rounded-lg text-xs font-bold transition ${
              mode === "register"
                ? "bg-white text-slate-900 shadow-xs dark:bg-slate-800 dark:text-white"
                : "text-slate-600 dark:text-slate-400"
            }`}
          >
            Daftar Baru
          </button>
        </div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-3">
          {mode === "register" && (
            <>
              <div>
                <label className="mb-1 block text-[11px] font-bold text-slate-700 dark:text-slate-300">
                  Nama Lengkap
                </label>
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Contoh: Siti Rahayu"
                  className="min-h-[40px] w-full rounded-xl border border-slate-200 bg-stone-50 px-3 text-xs focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white"
                />
              </div>
              <div>
                <label className="mb-1 block text-[11px] font-bold text-slate-700 dark:text-slate-300">
                  Peran Akun
                </label>
                <div className="grid grid-cols-2 gap-2">
                  {(["user", "agent"] as const).map((r) => (
                    <button
                      key={r}
                      type="button"
                      onClick={() => setRole(r)}
                      className={`min-h-[38px] rounded-xl border text-xs font-bold transition ${
                        role === r
                          ? "border-teal-600 bg-teal-50 text-teal-700 dark:border-teal-400 dark:bg-teal-500/15 dark:text-teal-300"
                          : "border-slate-200 bg-white text-slate-600 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-300"
                      }`}
                    >
                      {r === "user" ? "Pendatang / Pencari" : "Agen Properti"}
                    </button>
                  ))}
                </div>
              </div>
              {role === "agent" && (
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className="mb-1 block text-[11px] font-bold text-slate-700 dark:text-slate-300">
                      Nama Agensi
                    </label>
                    <input
                      type="text"
                      value={agencyName}
                      onChange={(e) => setAgencyName(e.target.value)}
                      placeholder="Griya Solo"
                      className="min-h-[40px] w-full rounded-xl border border-slate-200 bg-stone-50 px-3 text-xs focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="mb-1 block text-[11px] font-bold text-slate-700 dark:text-slate-300">
                      Nomor WhatsApp
                    </label>
                    <input
                      type="text"
                      value={phone}
                      onChange={(e) => setPhone(e.target.value)}
                      placeholder="0812xxxxxxxx"
                      className="min-h-[40px] w-full rounded-xl border border-slate-200 bg-stone-50 px-3 text-xs focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white"
                    />
                  </div>
                </div>
              )}
            </>
          )}

          <div>
            <label className="mb-1 block text-[11px] font-bold text-slate-700 dark:text-slate-300">
              Email
            </label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="nama@email.com"
              className="min-h-[40px] w-full rounded-xl border border-slate-200 bg-stone-50 px-3 text-xs focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white"
            />
          </div>

          <div>
            <label className="mb-1 block text-[11px] font-bold text-slate-700 dark:text-slate-300">
              Kata Sandi
            </label>
            <input
              type="password"
              required
              minLength={mode === "register" ? 8 : 1}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={mode === "register" ? "Minimal 8 karakter" : "Masukkan kata sandi"}
              className="min-h-[40px] w-full rounded-xl border border-slate-200 bg-stone-50 px-3 text-xs focus:border-teal-600 focus:bg-white focus:outline-hidden dark:border-slate-700 dark:bg-slate-950 dark:text-white"
            />
          </div>

          {error && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-[11px] font-semibold text-rose-700 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="flex min-h-[42px] w-full items-center justify-center gap-2 rounded-xl bg-teal-600 text-xs font-bold text-white hover:bg-teal-500 disabled:opacity-60"
          >
            {loading ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : mode === "login" ? (
              <LogIn className="h-4 w-4" aria-hidden="true" />
            ) : (
              <UserPlus className="h-4 w-4" aria-hidden="true" />
            )}
            <span>{mode === "login" ? "Masuk" : "Buat Akun"}</span>
          </button>
        </form>

        {SHOW_DEMO_ACCOUNTS && (
          <div className="mt-4 border-t border-slate-200 pt-3 dark:border-slate-800">
            <div className="mb-2 flex items-center gap-1.5 text-[11px] font-bold text-slate-600 dark:text-slate-400">
              <ShieldCheck className="h-3.5 w-3.5 text-teal-600 dark:text-teal-400" aria-hidden="true" />
              <span>Akses Cepat Akun Demo Lokal</span>
            </div>
            <div className="grid grid-cols-3 gap-1.5">
              {DEMO_ACCOUNTS.map((d) => (
                <button
                  key={d.email}
                  type="button"
                  disabled={loading}
                  onClick={() => void handleDemoLogin(d.email, d.password)}
                  className="min-h-[36px] rounded-lg border border-slate-200 bg-stone-50 px-2 py-1 text-[11px] font-bold text-slate-700 hover:border-teal-500 hover:bg-teal-50 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-200 dark:hover:bg-slate-800"
                >
                  {d.label}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
