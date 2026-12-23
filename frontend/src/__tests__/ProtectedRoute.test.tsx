import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi } from "vitest";
import { ProtectedRoute } from "../components/ProtectedRoute";

const mockAuth = vi.fn();
vi.mock("../context/AuthContext", () => ({
  useAuth: () => mockAuth(),
}));

describe("ProtectedRoute", () => {
  it("blocks access when requiredPermission is missing", () => {
    mockAuth.mockReturnValue({
      user: { id: "1", email: "f@test.local", roles: ["farmer"] },
      loading: false,
      hasPermission: () => false,
    });
    render(
      <MemoryRouter>
        <ProtectedRoute requiredPermission="audit.view">
          <div>Secret Audit</div>
        </ProtectedRoute>
      </MemoryRouter>
    );
    expect(screen.getByText(/Access Restricted/i)).toBeInTheDocument();
    expect(screen.queryByText(/Secret Audit/i)).not.toBeInTheDocument();
  });
});
