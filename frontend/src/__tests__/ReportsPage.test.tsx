import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { ReportsPage } from "../pages/ReportsPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: (p: string) => p === "reports.export" }),
}));

vi.mock("../api/services", () => ({
  reportsApi: {
    overview: vi.fn().mockResolvedValue({ available_reports: [{ id: "disease", name: "Disease Report", count: 3 }] }),
    disease: vi.fn().mockResolvedValue({ total_records: 3, summary: [] }),
    yield: vi.fn().mockResolvedValue({ total_records: 2, by_crop: [] }),
  },
}));

describe("ReportsPage", () => {
  it("renders export CSV and PDF buttons when authorized", async () => {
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
    expect(screen.getByRole("button", { name: /Export CSV/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Export PDF/i })).toBeInTheDocument();
  });
});
