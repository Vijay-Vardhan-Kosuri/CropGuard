import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi } from "vitest";
import { Layout } from "../components/Layout";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    user: { full_name: "Super Admin", roles: ["super_admin"], preferred_location: "Pune,IN" },
    logout: vi.fn(),
    hasPermission: () => true,
  }),
}));

describe("Layout Super Admin", () => {
  it("shows Users & RBAC and Audit Logs for super_admin", () => {
    render(
      <MemoryRouter>
        <Layout>
          <div>Main</div>
        </Layout>
      </MemoryRouter>
    );
    expect(screen.getByText("Users & RBAC")).toBeInTheDocument();
    expect(screen.getByText("Audit Logs")).toBeInTheDocument();
  });
});
