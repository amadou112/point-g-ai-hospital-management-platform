import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ComingSoon } from "@/components/layout/coming-soon";

describe("ComingSoon", () => {
  it("renders the module name and target phase", () => {
    render(<ComingSoon module="Patients" phase="Phase 2" />);

    expect(screen.getByText("Patients")).toBeInTheDocument();
    expect(screen.getByText(/Phase 2/)).toBeInTheDocument();
    expect(screen.getByText(/not yet built/i)).toBeInTheDocument();
  });
});
