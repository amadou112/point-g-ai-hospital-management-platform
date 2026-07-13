import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { Users } from "lucide-react";
import { StatCard } from "@/components/dashboard/stat-card";

describe("StatCard", () => {
  it("renders the label, value, and hint", () => {
    render(
      <StatCard
        label="Registered Patients"
        value={200}
        icon={Users}
        hint="200 registered today"
      />,
    );

    expect(screen.getByText("Registered Patients")).toBeInTheDocument();
    expect(screen.getByText("200")).toBeInTheDocument();
    expect(screen.getByText("200 registered today")).toBeInTheDocument();
  });

  it("shows a loading skeleton instead of the value when loading", () => {
    render(<StatCard label="Registered Patients" value={200} icon={Users} loading />);

    expect(screen.queryByText("200")).not.toBeInTheDocument();
  });
});
