import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { DashboardPage } from "../pages/DashboardPage";

vi.mock("../api/services", () => ({
  dashboardApi: {
    getDashboard: vi.fn().mockResolvedValue({
      role: "farmer",
      scope: "personal",
      summary: {
        total_farms: 2,
        total_cultivated_area: 14.5,
        total_disease_analyses: 4,
        healthy_scans: 3,
        diseased_scans: 1,
        pending_expert_reviews: 1,
        pending_recommendation_approvals: 1,
      },
      weather_summary: { location_name: "Pune,IN", temperature_c: 28, humidity_pct: 60, is_stale: false },
      charts: { disease_distribution: [], crop_distribution: [] },
    }),
  },
}));

describe("DashboardPage", () => {
  it("renders real summary KPIs from dashboard API", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <DashboardPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(await screen.findByText(/Farmer Dashboard/i)).toBeInTheDocument();
    expect(screen.getByText("2")).toBeInTheDocument();
    expect(screen.getByText(/28°C/)).toBeInTheDocument();
  });
});
