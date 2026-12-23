import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { DiseaseDetectionPage } from "../pages/DiseaseDetectionPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: (p: string) => p === "disease.analyze" }),
}));

vi.mock("../api/services", () => ({
  diseaseApi: { history: vi.fn().mockResolvedValue([]) },
  farmsApi: { listFields: vi.fn().mockResolvedValue([]) },
}));

describe("DiseaseDetectionPage", () => {
  it("renders drag-and-drop upload form and crop selector", async () => {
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
    expect(await screen.findByText(/AI Plant Disease Detection/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Analyze Crop Photograph/i })).toBeInTheDocument();
  });
});
