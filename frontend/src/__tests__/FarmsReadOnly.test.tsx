import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { FarmsPage } from "../pages/FarmsPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: () => false }),
}));

vi.mock("../api/services", () => ({
  farmsApi: {
    listFarms: vi.fn().mockResolvedValue([]),
    listCrops: vi.fn().mockResolvedValue([]),
    listCropCycles: vi.fn().mockResolvedValue([]),
    listFields: vi.fn().mockResolvedValue([]),
  },
}));

describe("FarmsPage Read-Only", () => {
  it("hides Add Farm form when user lacks farms.manage_own", async () => {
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
    expect(await screen.findByText(/Registered Farms \(0\)/i)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Add Farm" })).not.toBeInTheDocument();
  });
});
