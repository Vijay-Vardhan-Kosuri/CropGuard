import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { AuditLogsPage } from "../pages/AuditLogsPage";

vi.mock("../api/services", () => ({
  adminApi: {
    auditLogs: vi.fn().mockResolvedValue([{ id: "a1", actor_email: "admin@cropguard.local", action: "rbac.role_assigned", resource_type: "UserRoleAssignment", severity: "info", ip_address: "127.0.0.1", created_at: new Date().toISOString() }]),
  },
}));

describe("AuditLogsPage", () => {
  it("renders audit log entries", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <AuditLogsPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(await screen.findByText("rbac.role_assigned")).toBeInTheDocument();
  });
});
