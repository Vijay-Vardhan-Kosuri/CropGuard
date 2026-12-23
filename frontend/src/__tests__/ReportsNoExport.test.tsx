import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { ReportsPage } from "../pages/ReportsPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: () => false }),
}));

vi.mock("../api/services", () => ({
  reportsApi: {
    overview: vi.fn().mockResolvedValue({ available_reports: [] }),
    disease: vi.fn().mockResolvedValue({ total_records: 0, summary: [] }),
    yield: vi.fn().mockResolvedValue({ total_records: 0, by_crop: [] }),
  },
}));

describe("ReportsPage No Export", () => {
  it("hides export buttons when user lacks reports.export", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <ReportsPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    expect(await screen.findByText(/Reports & Analytics/i)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Export CSV/i })).not.toBeInTheDocument();
  });
});
