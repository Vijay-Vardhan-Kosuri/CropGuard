import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi } from "vitest";
import { LoginPage } from "../pages/LoginPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ login: vi.fn().mockResolvedValue({}), user: null, loading: false }),
}));

describe("LoginPage", () => {
  it("renders email, password, and quick-fill role buttons", () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <LoginPage />
        </ToastProvider>
      </MemoryRouter>
    );
    expect(screen.getByLabelText(/Email Address/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Password/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Farmer" }));
    expect((screen.getByLabelText(/Email Address/i) as HTMLInputElement).value).toBe("farmer@cropguard.local");
  });
});
