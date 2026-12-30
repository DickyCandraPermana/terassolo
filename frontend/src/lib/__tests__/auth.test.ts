import { beforeEach, describe, expect, it } from "vitest";
import {
  clearAuthSession,
  formatRupiahShort,
  getStoredToken,
  getStoredUser,
  saveAuthSession,
} from "../auth";
import type { UserInfo } from "../../types/terassolo";

const SAMPLE_USER: UserInfo = {
  id: "usr-1",
  email: "agen@terassolo.local",
  full_name: "Agen Solo",
  role: "agent",
  is_active: true,
  phone: "081234567890",
  agency_name: "Solo Properti",
};

describe("auth session storage and formatting", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("persists and clears token and user profile", () => {
    expect(getStoredToken()).toBeNull();
    expect(getStoredUser()).toBeNull();

    saveAuthSession("jwt-token-123", SAMPLE_USER);
    expect(getStoredToken()).toBe("jwt-token-123");
    expect(getStoredUser()).toEqual(SAMPLE_USER);

    clearAuthSession();
    expect(getStoredToken()).toBeNull();
    expect(getStoredUser()).toBeNull();
  });

  it("formats IDR amounts cleanly for total, monthly, and yearly periods", () => {
    expect(formatRupiahShort(1_250_000_000)).toBe("Rp 1,25 M");
    expect(formatRupiahShort(650_000_000)).toBe("Rp 650 jt");
    expect(formatRupiahShort(1_500_000, "bulan")).toBe("Rp 1,5 jt/bln");
    expect(formatRupiahShort(25_000_000, "tahun")).toBe("Rp 25 jt/thn");
    expect(formatRupiahShort(null)).toBe("-");
  });
});
