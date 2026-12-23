import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { CloudSun, Wind, Droplets, Thermometer, AlertTriangle } from "lucide-react";
import { weatherApi } from "../api/services";
import { useAuth } from "../context/AuthContext";

export function WeatherPage() {
  const { user } = useAuth();
  const [location, setLocation] = useState(user?.preferred_location || "Pune,IN");
  const [queryLoc, setQueryLoc] = useState(user?.preferred_location || "Pune,IN");
  const [crop, setCrop] = useState("Tomato");

  const { data: currentData, isLoading } = useQuery({
    queryKey: ["weather-current", queryLoc, crop],
    queryFn: () => weatherApi.current(queryLoc, crop),
  });

  const { data: forecastData } = useQuery({
    queryKey: ["weather-forecast", queryLoc],
    queryFn: () => weatherApi.forecast(queryLoc, 5),
  });

  const w = currentData?.weather;
  const advisories = currentData?.advisories || [];
  const forecast = forecastData?.forecast || [];

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setQueryLoc(location);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Weather Intelligence</h1>
          <p className="text-sm text-[#5A6658]">
            Location-based weather telemetry, 5-day forecast, and crop-specific farming advisories.
          </p>
        </div>

        <form onSubmit={handleSearch} className="flex flex-wrap gap-2">
          <input
            className="input-field w-44"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="City,Country"
          />
          <select className="input-field w-36" value={crop} onChange={(e) => setCrop(e.target.value)}>
            <option value="Tomato">Tomato</option>
            <option value="Rice">Rice</option>
            <option value="Wheat">Wheat</option>
            <option value="Maize">Maize</option>
            <option value="Cotton">Cotton</option>
            <option value="Potato">Potato</option>
          </select>
          <button type="submit" className="btn-primary">Update</button>
        </form>
      </div>

      {w?.is_stale && (
        <div className="card p-4 border-amber-300 bg-amber-50 text-xs text-amber-900 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>
            Weather data notice ({w.api_status}): Displaying cached or baseline telemetry (fetched{" "}
            {new Date(w.fetched_at).toLocaleString()}). Configure <code>WEATHER_API_KEY</code> for live feeds.
          </span>
        </div>
      )}

      {isLoading ? (
        <p className="text-sm text-[#5A6658]">Loading weather data...</p>
      ) : (
        w && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="card p-5">
              <div className="flex justify-between text-xs text-[#5A6658]">
                <span>Temperature</span>
                <Thermometer className="w-4 h-4 text-[#2F6B3B]" />
              </div>
              <div className="text-2xl font-bold mt-2">{w.temperature_c}°C</div>
              <div className="text-xs text-[#5A6658] mt-1">{w.condition}</div>
            </div>
            <div className="card p-5">
              <div className="flex justify-between text-xs text-[#5A6658]">
                <span>Humidity</span>
                <Droplets className="w-4 h-4 text-[#2F6B3B]" />
              </div>
              <div className="text-2xl font-bold mt-2">{w.humidity_pct}%</div>
              <div className="text-xs text-[#5A6658] mt-1">Relative humidity</div>
            </div>
            <div className="card p-5">
              <div className="flex justify-between text-xs text-[#5A6658]">
                <span>Rainfall</span>
                <CloudSun className="w-4 h-4 text-[#2F6B3B]" />
              </div>
              <div className="text-2xl font-bold mt-2">{w.rainfall_mm} mm</div>
              <div className="text-xs text-[#5A6658] mt-1">{w.rainfall_probability_pct}% probability</div>
            </div>
            <div className="card p-5">
              <div className="flex justify-between text-xs text-[#5A6658]">
                <span>Wind Speed</span>
                <Wind className="w-4 h-4 text-[#2F6B3B]" />
              </div>
              <div className="text-2xl font-bold mt-2">{w.wind_speed_kmh} km/h</div>
              <div className="text-xs text-[#5A6658] mt-1">Provider: {w.provider}</div>
            </div>
          </div>
        )
      )}

      {/* Advisories */}
      <div className="card p-5 space-y-3">
        <h2 className="text-base font-semibold">Crop-Specific Farming Advisories ({crop})</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {advisories.map((adv: any, idx: number) => (
            <div key={idx} className="border border-[#E3DFD3] rounded-md p-4 bg-[#FAF8F3]">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-sm">{adv.title}</span>
                <span className="text-[11px] px-2 py-0.5 rounded bg-[#EBF3EC] text-[#25572F] uppercase">
                  {adv.severity}
                </span>
              </div>
              <p className="text-xs text-[#4A5548] mt-1.5">{adv.message}</p>
            </div>
          ))}
        </div>
      </div>

      {/* 5-day Forecast */}
      <div className="card p-5">
        <h2 className="text-base font-semibold mb-3">5-Day Outlook</h2>
        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
          {forecast.map((day: any) => (
            <div key={day.date} className="border border-[#E3DFD3] rounded p-3 text-center">
              <div className="text-xs font-medium text-[#5A6658]">{day.date}</div>
              <div className="text-base font-bold mt-1">
                {day.temp_min_c}° / {day.temp_max_c}°C
              </div>
              <div className="text-xs text-[#5A6658] mt-1">{day.condition}</div>
              <div className="text-[11px] text-[#2F6B3B] mt-1">Rain: {day.rainfall_probability_pct}%</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
