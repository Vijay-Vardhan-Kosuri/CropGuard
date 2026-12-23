import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { YieldPredictionPage } from "../pages/YieldPredictionPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../api/services", () => ({
  yieldApi: { history: vi.fn().mockResolvedValue([]) },
}));

describe("YieldPredictionPage", () => {
  it("renders agronomic prediction form", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <YieldPredictionPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    expect(await screen.findByText(/AI Crop Yield Prediction/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Predict Crop Yield/i })).toBeInTheDocument();
  });
});
