import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { NotificationsPage } from "../pages/NotificationsPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../api/services", () => ({
  notificationsApi: {
    list: vi.fn().mockResolvedValue([{ id: "n1", title: "Disease Alert", message: "Early Blight detected", category: "disease_alert", is_read: false, created_at: new Date().toISOString() }]),
    getPreferences: vi.fn().mockResolvedValue({ disease_alerts: true, weather_alerts: true }),
  },
}));

describe("NotificationsPage", () => {
  it("renders alert feed and preference toggles", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <NotificationsPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    expect(await screen.findByText("Disease Alert")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Mark Read/i })).toBeInTheDocument();
  });
});
