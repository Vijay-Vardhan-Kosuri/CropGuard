import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { ToastProvider, useToast } from "../context/ToastContext";

function TriggerToast() {
  const { showToast } = useToast();
  return <button onClick={() => showToast("Saved!", "success")}>Trigger</button>;
}

describe("ToastContext", () => {
  it("renders toast message when triggered", async () => {
    const { getByText } = render(
      <ToastProvider>
        <TriggerToast />
      </ToastProvider>
    );
    getByText("Trigger").click();
    expect(await screen.findByRole("status")).toHaveTextContent("Saved!");
  });
});
