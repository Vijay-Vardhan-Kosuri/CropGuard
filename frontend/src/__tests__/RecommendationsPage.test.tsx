import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { RecommendationsPage } from "../pages/RecommendationsPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../api/services", () => ({
  recommendationsApi: {
    list: vi.fn().mockResolvedValue([
      {
        id: "r1",
        crop_name: "Tomato",
        disease_name: "Early Blight",
        summary: "Remove infected leaves.",
        preventive_actions: ["Improve spacing"],
        safety_precautions: "Follow label safety.",
        source_type: "ai_generated",
        approval_status: "pending_approval",
        approved_by_name: "",
      },
    ]),
  },
}));

describe("RecommendationsPage", () => {
  it("shows AI-Generated badge and Approve button for experts", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <RecommendationsPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    expect(await screen.findByText(/Early Blight/i)).toBeInTheDocument();
    expect(screen.getByText("AI-Generated")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Approve/i })).toBeInTheDocument();
  });
});
