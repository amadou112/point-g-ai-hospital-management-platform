import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { NextIntlClientProvider } from "next-intl";
import { ComingSoon } from "@/components/layout/coming-soon";
import messages from "@/messages/en.json";

describe("ComingSoon", () => {
  it("renders the module name and target phase", () => {
    render(
      <NextIntlClientProvider locale="en" messages={messages}>
        <ComingSoon moduleKey="patients" phaseKey="phase2" />
      </NextIntlClientProvider>,
    );

    expect(screen.getByText("Patients")).toBeInTheDocument();
    expect(screen.getByText(/Phase 2/)).toBeInTheDocument();
    expect(screen.getByText(/not yet built/i)).toBeInTheDocument();
  });
});
