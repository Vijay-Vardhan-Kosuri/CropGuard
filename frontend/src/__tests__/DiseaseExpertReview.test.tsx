import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { DiseaseDetectionPage } from "../pages/DiseaseDetectionPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: (p: string) => p === "disease.review" }),
}));

vi.mock("../api/services", () => ({
  diseaseApi: {
    history: vi.fn().mockResolvedValue([
      { id: "d1", crop_name: "Rice", disease_name: "Rice Blast", confidence_score: 0.88, severity: "moderate", review_status: "pending" },
    ]),
  },
  farmsApi: { listFields: vi.fn().mockResolvedValue([]) },
}));

describe("DiseaseDetectionPage Expert View", () => {
  it("shows Review button for Agricultural Experts", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <DiseaseDetectionPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    expect(await screen.findByRole("button", { name: "Review" })).toBeInTheDocument();
  });
});
