import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { ProfilePage } from "../pages/ProfilePage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: { full_name: "Ramesh Patil", phone: "999", preferred_location: "Pune,IN", region: "MH" }, refreshProfile: vi.fn() }),
}));

vi.mock("../api/services", () => ({
  authApi: { loginHistory: vi.fn().mockResolvedValue([]) },
}));

describe("ProfilePage", () => {
  it("renders profile form and password change form", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <ProfilePage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    expect(await screen.findByText(/Personal & Farming Profile/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Save Profile/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Update Password/i })).toBeInTheDocument();
  });
});
