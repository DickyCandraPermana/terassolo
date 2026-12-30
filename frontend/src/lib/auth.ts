import type { UserInfo } from "../types/terassolo";

const TOKEN_KEY = "terassolo-access-token-v1";
const USER_KEY = "terassolo-user-v1";

export function getStoredToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function getStoredUser(): UserInfo | null {
  try {
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as UserInfo;
  } catch {
    return null;
  }
}

export function saveAuthSession(token: string, user: UserInfo): void {
  try {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  } catch {
    /* ignore storage failures */
  }
}

export function clearAuthSession(): void {
  try {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  } catch {
    /* ignore */
  }
}

export function formatRupiahShort(amount: number | null | undefined, period?: string): string {
  if (amount == null || !Number.isFinite(amount)) return "-";
  let main: string;
  if (amount >= 1_000_000_000) {
    main = `Rp ${(amount / 1_000_000_000).toFixed(2).replace(".", ",")} M`;
  } else if (amount >= 1_000_000) {
    const jt = amount / 1_000_000;
    main = `Rp ${(jt % 1 === 0 ? jt.toFixed(0) : jt.toFixed(1)).replace(".", ",")} jt`;
  } else if (amount >= 1_000) {
    main = `Rp ${Math.round(amount / 1_000).toLocaleString("id-ID")} rb`;
  } else {
    main = `Rp ${amount.toLocaleString("id-ID")}`;
  }
  if (period === "bulan") return `${main}/bln`;
  if (period === "tahun") return `${main}/thn`;
  return main;
}
