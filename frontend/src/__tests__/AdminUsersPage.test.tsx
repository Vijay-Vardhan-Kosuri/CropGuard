import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { AdminUsersPage } from "../pages/AdminUsersPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ hasPermission: () => true }),
}));

vi.mock("../api/services", () => ({
  adminApi: {
    users: vi.fn().mockResolvedValue([{ id: "u1", full_name: "Ramesh Patil", email: "farmer@cropguard.local", roles: ["farmer"], is_active: true }]),
    roles: vi.fn().mockResolvedValue([{ id: "r1", code: "farmer", name: "Farmer" }]),
  },
}));

describe("AdminUsersPage", () => {
  it("renders user table and RBAC controls", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <ToastProvider>
          <MemoryRouter>
            <AdminUsersPage />
          </MemoryRouter>
        </ToastProvider>
      </QueryClientProvider>
    );
    expect(await screen.findByText("Ramesh Patil")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Deactivate/i })).toBeInTheDocument();
  });
});
