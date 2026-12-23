import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { DashboardPage } from "../pages/DashboardPage";

vi.mock("../api/services", () => ({
  dashboardApi: {
    getDashboard: vi.fn().mockResolvedValue({
      role: "admin",
      scope: "global",
      summary: { total_farms: 5, total_cultivated_area: 50, total_disease_analyses: 12 },
      weather_summary: { location_name: "Nagpur", temperature_c: 31, humidity_pct: 55, is_stale: false },
      charts: { disease_distribution: [], crop_distribution: [] },
      admin_metrics: { total_users: 8, active_users: 8, field_inspections: 3, audit_events_count: 25 },
    }),
  },
}));

describe("DashboardPage Admin View", () => {
  it("displays admin_metrics cards when returned by API", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <DashboardPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(await screen.findByText(/Admin Dashboard/i)).toBeInTheDocument();
    expect(screen.getByText("25")).toBeInTheDocument();
  });
});
