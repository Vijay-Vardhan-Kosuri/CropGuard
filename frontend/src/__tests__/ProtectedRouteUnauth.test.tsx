import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi } from "vitest";
import { ProtectedRoute } from "../components/ProtectedRoute";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: null, loading: false, hasPermission: () => false }),
}));

describe("ProtectedRoute Unauthenticated", () => {
  it("redirects unauthenticated user away from protected content", () => {
    render(
      <MemoryRouter initialEntries={["/dashboard"]}>
        <ProtectedRoute>
          <div>Private Dashboard</div>
        </ProtectedRoute>
      </MemoryRouter>
    );
    expect(screen.queryByText("Private Dashboard")).not.toBeInTheDocument();
  });
});
