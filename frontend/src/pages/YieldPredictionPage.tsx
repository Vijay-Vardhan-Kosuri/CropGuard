import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { TrendingUp, Info } from "lucide-react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";
import { yieldApi } from "../api/services";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import type { YieldPrediction } from "../types";

const CROPS = ["Rice", "Wheat", "Maize", "Cotton", "Tomato", "Potato", "Chilli", "Groundnut", "Soybean", "Sugarcane"];

export function YieldPredictionPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const qc = useQueryClient();
  const canPredict = hasPermission("yield.predict");

  const [form, setForm] = useState({
    crop_name: "Wheat",
    area_hectares: 4.5,
    soil_type: "loam",
    irrigation_method: "drip",
    rainfall_mm: 680,
    temperature_c: 25.5,
    humidity_pct: 62,
    nitrogen_ppm: 110,
    phosphorus_ppm: 45,
    potassium_ppm: 85,
    fertilizer_kg_ha: 140,
    soil_ph: 6.7,
    historical_yield_kg_ha: 3600,
  });
  const [latest, setLatest] = useState<YieldPrediction | null>(null);

  const { data: historyData } = useQuery({ queryKey: ["yield-history"], queryFn: yieldApi.history });
  const history: YieldPrediction[] = historyData?.results || historyData || [];

  const predictMut = useMutation({
    mutationFn: yieldApi.predict,
    onSuccess: (res) => {
      setLatest(res);
      qc.invalidateQueries({ queryKey: ["yield-history"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
      showToast("Yield prediction generated.");
    },
    onError: (err: any) => {
      showToast(err.response?.data?.error?.message || "Prediction failed.", "error");
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    predictMut.mutate(form);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">AI Crop Yield Prediction</h1>
        <p className="text-sm text-[#5A6658]">
          Estimate crop yield per hectare and total production using trained regression models.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {canPredict && (
          <form onSubmit={handleSubmit} className="card p-6 space-y-4">
            <h2 className="text-base font-semibold flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-[#2F6B3B]" /> Agronomic Parameters
            </h2>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium mb-1">Crop</label>
                <select className="input-field" value={form.crop_name} onChange={(e) => setForm({ ...form, crop_name: e.target.value })}>
                  {CROPS.map((c) => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Area (Hectares)</label>
                <input type="number" step="0.1" min="0.1" className="input-field" value={form.area_hectares} onChange={(e) => setForm({ ...form, area_hectares: +e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Soil Type</label>
                <select className="input-field" value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })}>
                  <option value="loam">Loam</option>
                  <option value="alluvial">Alluvial</option>
                  <option value="black_cotton">Black Cotton</option>
                  <option value="clay">Clay</option>
                  <option value="sandy">Sandy</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Irrigation Method</label>
                <select className="input-field" value={form.irrigation_method} onChange={(e) => setForm({ ...form, irrigation_method: e.target.value })}>
                  <option value="drip">Drip</option>
                  <option value="sprinkler">Sprinkler</option>
                  <option value="furrow">Furrow</option>
                  <option value="rainfed">Rainfed</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Rainfall (mm)</label>
                <input type="number" className="input-field" value={form.rainfall_mm} onChange={(e) => setForm({ ...form, rainfall_mm: +e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Temperature (°C)</label>
                <input type="number" step="0.1" className="input-field" value={form.temperature_c} onChange={(e) => setForm({ ...form, temperature_c: +e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Humidity (%)</label>
                <input type="number" min="0" max="100" className="input-field" value={form.humidity_pct} onChange={(e) => setForm({ ...form, humidity_pct: +e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Historical Yield (kg/ha)</label>
                <input type="number" className="input-field" value={form.historical_yield_kg_ha} onChange={(e) => setForm({ ...form, historical_yield_kg_ha: +e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Fertilizer (kg/ha)</label>
                <input type="number" className="input-field" value={form.fertilizer_kg_ha} onChange={(e) => setForm({ ...form, fertilizer_kg_ha: +e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Soil pH</label>
                <input type="number" step="0.1" min="0" max="14" className="input-field" value={form.soil_ph} onChange={(e) => setForm({ ...form, soil_ph: +e.target.value })} />
              </div>
            </div>
            <button type="submit" disabled={predictMut.isPending} className="btn-primary w-full">
              {predictMut.isPending ? "Calculating Estimate..." : "Predict Crop Yield"}
            </button>
          </form>
        )}

        {/* Latest Output */}
        <div className="card p-6 space-y-4">
          <h2 className="text-base font-semibold">Prediction Estimate</h2>
          {!latest ? (
            <div className="py-12 text-center text-sm text-[#5A6658]">
              Submit agronomic parameters to run the regression pipeline.
            </div>
          ) : (
            <>
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 rounded bg-[#FAF8F3] border border-[#E3DFD3]">
                  <div className="text-xs text-[#5A6658]">Predicted Yield / Hectare</div>
                  <div className="text-2xl font-bold text-[#2F6B3B]">
                    {latest.predicted_yield_kg_per_hectare.toLocaleString()} kg/ha
                  </div>
                  <div className="text-[11px] text-[#5A6658] mt-1">
                    Range: {latest.uncertainty_low_kg_ha.toLocaleString()} – {latest.uncertainty_high_kg_ha.toLocaleString()} kg/ha
                  </div>
                </div>
                <div className="p-4 rounded bg-[#FAF8F3] border border-[#E3DFD3]">
                  <div className="text-xs text-[#5A6658]">Expected Total Production</div>
                  <div className="text-2xl font-bold">
                    {latest.expected_total_production_kg.toLocaleString()} kg
                  </div>
                  <div className="text-[11px] text-[#5A6658] mt-1">
                    Vs Historical: {latest.historical_comparison_pct >= 0 ? "+" : ""}{latest.historical_comparison_pct}%
                  </div>
                </div>
              </div>

              {latest.influencing_factors?.length > 0 && (
                <div className="h-44">
                  <div className="text-xs font-medium text-[#5A6658] mb-2">Top Influencing Factors</div>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={latest.influencing_factors} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="#E3DFD3" />
                      <XAxis type="number" tick={{ fontSize: 10 }} />
                      <YAxis type="category" dataKey="feature" width={120} tick={{ fontSize: 10 }} />
                      <Tooltip />
                      <Bar dataKey="importance" fill="#2F6B3B" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}

              <div className="p-3 rounded bg-[#FAF8F3] border border-[#E3DFD3] text-xs text-[#4A5548] flex gap-2">
                <Info className="w-4 h-4 shrink-0 text-[#2F6B3B]" />
                <span>{latest.disclaimer}</span>
              </div>
            </>
          )}
        </div>
      </div>

      {/* History */}
      <div className="card p-5 overflow-x-auto">
        <h2 className="text-base font-semibold mb-3">Yield Prediction History</h2>
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-[#5A6658] border-b border-[#E3DFD3]">
            <tr>
              <th className="py-2 pr-4">Crop</th>
              <th className="py-2 pr-4">Predicted (kg/ha)</th>
              <th className="py-2 pr-4">Expected Total (kg)</th>
              <th className="py-2 pr-4">Vs Historical</th>
              <th className="py-2">Model</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E3DFD3]">
            {history.map((item) => (
              <tr key={item.id}>
                <td className="py-2.5 pr-4 font-medium">{item.crop_name}</td>
                <td className="py-2.5 pr-4">{item.predicted_yield_kg_per_hectare.toLocaleString()}</td>
                <td className="py-2.5 pr-4">{item.expected_total_production_kg.toLocaleString()}</td>
                <td className="py-2.5 pr-4">{item.historical_comparison_pct}%</td>
                <td className="py-2.5 text-xs text-[#5A6658]">{item.model_name}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
