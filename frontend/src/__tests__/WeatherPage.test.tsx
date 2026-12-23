import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { describe, it, expect, vi } from "vitest";
import { WeatherPage } from "../pages/WeatherPage";

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: { preferred_location: "Pune,IN" } }),
}));

vi.mock("../api/services", () => ({
  weatherApi: {
    current: vi.fn().mockResolvedValue({
      weather: {
        location_name: "Pune,IN",
        temperature_c: 29,
        humidity_pct: 64,
        rainfall_mm: 0,
        rainfall_probability_pct: 15,
        wind_speed_kmh: 12,
        condition: "Clear",
        provider: "offline_baseline",
        is_stale: true,
        api_status: "provider_unconfigured",
        fetched_at: new Date().toISOString(),
      },
      advisories: [{ category: "irrigation", severity: "low", title: "Normal Irrigation Window", message: "Proceed normally." }],
    }),
    forecast: vi.fn().mockResolvedValue({ forecast: [] }),
  },
}));

describe("WeatherPage", () => {
  it("displays stale data notice and crop advisories", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <WeatherPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(await screen.findByText(/29°C/)).toBeInTheDocument();
    expect(screen.getByText(/Normal Irrigation Window/i)).toBeInTheDocument();
    expect(screen.getByText(/Weather data notice/i)).toBeInTheDocument();
  });
});
