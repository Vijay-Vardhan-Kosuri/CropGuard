import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { KnowledgeCenterPage } from "../pages/KnowledgeCenterPage";

vi.mock("../api/services", () => ({
  recommendationsApi: { knowledgeBase: vi.fn().mockResolvedValue([{ id: "1", disease_name: "Early Blight", scientific_name: "Alternaria solani", affected_crops: ["Tomato"], symptoms: "Target spots", ipm_recommendations: "Rotate crops" }]) },
  knowledgeApi: { articles: vi.fn().mockResolvedValue([]), faqs: vi.fn().mockResolvedValue([]) },
}));

describe("KnowledgeCenterPage", () => {
  it("displays disease reference cards and search input", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <KnowledgeCenterPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(await screen.findByText("Early Blight")).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/Search crops/i)).toBeInTheDocument();
  });
});
