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
      weather: { location_name: "Pune,IN", temperature_c: 26, humidity_pct: 58, rainfall_mm: 0, rainfall_probability_pct: 10, wind_speed_kmh: 9, condition: "Clear", provider: "openweathermap", is_stale: false, api_status: "live", fetched_at: new Date().toISOString() },
      advisories: [],
    }),
    forecast: vi.fn().mockResolvedValue({ forecast: [{ date: "2026-12-24", temp_min_c: 20, temp_max_c: 29, condition: "Clear", rainfall_probability_pct: 10 }] }),
  },
}));

describe("WeatherPage Live", () => {
  it("hides stale notice when live data is fresh and shows forecast", async () => {
    const qc = new QueryClient();
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter>
          <WeatherPage />
        </MemoryRouter>
      </QueryClientProvider>
    );
    expect(await screen.findByText("2026-12-24")).toBeInTheDocument();
    expect(screen.queryByText(/Weather data notice/i)).not.toBeInTheDocument();
  });
});
