import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi } from "vitest";
import { LoginPage } from "../pages/LoginPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ login: vi.fn(), user: null, loading: false }),
}));

describe("LoginPage Reset Flow", () => {
  it("switches to password reset form when Forgot password clicked", () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <LoginPage />
        </ToastProvider>
      </MemoryRouter>
    );
    fireEvent.click(screen.getByText(/Forgot password/i));
    expect(screen.getByText(/Reset Password/i)).toBeInTheDocument();
  });
});
