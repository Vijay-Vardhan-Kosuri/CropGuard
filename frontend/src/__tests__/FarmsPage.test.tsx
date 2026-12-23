import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { FarmsPage } from "../pages/FarmsPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../api/services", () => ({
  farmsApi: {
    listFarms: vi.fn().mockResolvedValue([{ id: "1", name: "Green Valley", location_name: "Pune", region: "MH", total_area: 5, area_unit: "hectares", water_availability: "moderate", fields_count: 1 }]),
    listCrops: vi.fn().mockResolvedValue([]),
    listCropCycles: vi.fn().mockResolvedValue([]),
    listFields: vi.fn().mockResolvedValue([]),
  },
}));

describe("FarmsPage", () => {
  it("renders registered farms and management forms", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <FarmsPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    const matches = await screen.findAllByText("Green Valley", {}, { timeout: 4000 });
    expect(matches.length).toBeGreaterThan(0);
    expect(screen.getByRole("button", { name: "Add Farm" })).toBeInTheDocument();
  });
});
