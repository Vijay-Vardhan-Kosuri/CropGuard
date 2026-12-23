import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi } from "vitest";
import { Layout } from "../components/Layout";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({
    user: { full_name: "Farmer User", roles: ["farmer"], preferred_location: "Pune,IN" },
    logout: vi.fn(),
    hasPermission: (p: string) => p.startsWith("farms.") || p.startsWith("disease.") || p === "weather.view",
  }),
}));

describe("Layout", () => {
  it("hides admin links for farmer role", () => {
    render(
      <MemoryRouter>
        <Layout>
          <div>Child Content</div>
        </Layout>
      </MemoryRouter>
    );
    expect(screen.getByText("Farms & Crops")).toBeInTheDocument();
    expect(screen.queryByText("Audit Logs")).not.toBeInTheDocument();
    expect(screen.queryByText("Users & RBAC")).not.toBeInTheDocument();
  });
});
