import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { BrandMark } from "../BrandMark";

describe("BrandMark (v2.0 Hex-Teras)", () => {
  it("renders TerasSolo wordmark and optional subtitle", () => {
    render(<BrandMark size="md" subtitle="Solo Raya · 2.262 zona" />);
    expect(screen.getByText(/Teras/i)).toBeTruthy();
    expect(screen.getByText(/Solo Raya · 2.262 zona/i)).toBeTruthy();
  });
});
