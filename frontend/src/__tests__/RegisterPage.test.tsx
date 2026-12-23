import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, it, expect, vi } from "vitest";
import { RegisterPage } from "../pages/RegisterPage";
import { ToastProvider } from "../context/ToastContext";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ register: vi.fn().mockResolvedValue({}), user: null, loading: false }),
}));

describe("RegisterPage", () => {
  it("shows error when passwords do not match", () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <RegisterPage />
        </ToastProvider>
      </MemoryRouter>
    );
    const inputs = document.querySelectorAll("input[type='password']");
    fireEvent.change(inputs[0], { target: { value: "Password123!" } });
    fireEvent.change(inputs[1], { target: { value: "Different123!" } });
    fireEvent.submit(document.querySelector("form")!);
    expect(screen.getByRole("alert")).toHaveTextContent(/do not match/i);
  });
});
