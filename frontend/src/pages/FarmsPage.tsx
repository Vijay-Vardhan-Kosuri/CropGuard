import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Trash2, MapPin, Droplets, Sprout } from "lucide-react";
import { farmsApi } from "../api/services";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export function FarmsPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const qc = useQueryClient();
  const canManage = hasPermission("farms.manage_own");

  const { data: farmsData, isLoading } = useQuery({ queryKey: ["farms"], queryFn: farmsApi.listFarms });
  const { data: cropsData } = useQuery({ queryKey: ["crops"], queryFn: farmsApi.listCrops });
  const { data: cyclesData } = useQuery({ queryKey: ["crop-cycles"], queryFn: farmsApi.listCropCycles });
  const { data: fieldsData } = useQuery({ queryKey: ["fields"], queryFn: farmsApi.listFields });

  const farms = farmsData?.results || farmsData || [];
  const crops = cropsData?.results || cropsData || [];
  const cycles = cyclesData?.results || cyclesData || [];
  const fields = fieldsData?.results || fieldsData || [];

  const [farmForm, setFarmForm] = useState({
    name: "",
    location_name: "",
    region: "",
    total_area: "5.0",
    area_unit: "hectares",
    water_availability: "moderate",
  });

  const [fieldForm, setFieldForm] = useState({
    farm: "",
    name: "",
    area: "2.0",
    soil_type: "loam",
    irrigation_method: "drip",
    ph_level: "6.5",
  });

  const [cycleForm, setCycleForm] = useState({
    field: "",
    crop: "",
    sowing_date: new Date().toISOString().slice(0, 10),
    expected_harvest_date: new Date(Date.now() + 90 * 86400000).toISOString().slice(0, 10),
    growth_stage: "germination",
  });

  const createFarmMut = useMutation({
    mutationFn: farmsApi.createFarm,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["farms"] });
      setFarmForm({ name: "", location_name: "", region: "", total_area: "5.0", area_unit: "hectares", water_availability: "moderate" });
      showToast("Farm registered.");
    },
    onError: () => showToast("Could not register farm.", "error"),
  });

  const deleteFarmMut = useMutation({
    mutationFn: farmsApi.deleteFarm,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["farms"] });
      showToast("Farm removed.");
    },
  });

  const createFieldMut = useMutation({
    mutationFn: farmsApi.createField,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["farms"] });
      qc.invalidateQueries({ queryKey: ["fields"] });
      setFieldForm({ ...fieldForm, name: "" });
      showToast("Field added.");
    },
    onError: () => showToast("Could not add field.", "error"),
  });

  const createCycleMut = useMutation({
    mutationFn: farmsApi.createCropCycle,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["crop-cycles"] });
      showToast("Crop cycle started.");
    },
    onError: () => showToast("Could not create crop cycle.", "error"),
  });

  const updateStageMut = useMutation({
    mutationFn: ({ id, growth_stage }: { id: string; growth_stage: string }) =>
      farmsApi.updateCropCycle(id, { growth_stage }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["crop-cycles"] });
      showToast("Growth stage updated.");
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Farms, Fields & Crop Cycles</h1>
        <p className="text-sm text-[#5A6658]">Manage agricultural land, soil profiles, irrigation, and active crops.</p>
      </div>

      {canManage && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          {/* Register Farm */}
          <form
            className="card p-5 space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              createFarmMut.mutate(farmForm);
            }}
          >
            <h2 className="text-sm font-semibold flex items-center gap-2">
              <Plus className="w-4 h-4 text-[#2F6B3B]" /> Register Farm
            </h2>
            <input
              required
              placeholder="Farm Name"
              className="input-field"
              value={farmForm.name}
              onChange={(e) => setFarmForm({ ...farmForm, name: e.target.value })}
            />
            <input
              required
              placeholder="Location (e.g. Baramati, Pune)"
              className="input-field"
              value={farmForm.location_name}
              onChange={(e) => setFarmForm({ ...farmForm, location_name: e.target.value })}
            />
            <div className="grid grid-cols-2 gap-2">
              <input
                required
                placeholder="Region"
                className="input-field"
                value={farmForm.region}
                onChange={(e) => setFarmForm({ ...farmForm, region: e.target.value })}
              />
              <input
                required
                type="number"
                step="0.1"
                min="0.1"
                placeholder="Area"
                className="input-field"
                value={farmForm.total_area}
                onChange={(e) => setFarmForm({ ...farmForm, total_area: e.target.value })}
              />
            </div>
            <div className="grid grid-cols-2 gap-2">
              <select
                className="input-field"
                value={farmForm.area_unit}
                onChange={(e) => setFarmForm({ ...farmForm, area_unit: e.target.value })}
              >
                <option value="hectares">Hectares</option>
                <option value="acres">Acres</option>
              </select>
              <select
                className="input-field"
                value={farmForm.water_availability}
                onChange={(e) => setFarmForm({ ...farmForm, water_availability: e.target.value })}
              >
                <option value="abundant">Abundant Water</option>
                <option value="moderate">Moderate Water</option>
                <option value="scarce">Scarce Water</option>
              </select>
            </div>
            <button type="submit" disabled={createFarmMut.isPending} className="btn-primary w-full">
              Add Farm
            </button>
          </form>

          {/* Add Field */}
          <form
            className="card p-5 space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              createFieldMut.mutate(fieldForm);
            }}
          >
            <h2 className="text-sm font-semibold flex items-center gap-2">
              <MapPin className="w-4 h-4 text-[#2F6B3B]" /> Add Field to Farm
            </h2>
            <select
              required
              className="input-field"
              value={fieldForm.farm}
              onChange={(e) => setFieldForm({ ...fieldForm, farm: e.target.value })}
            >
              <option value="">Select Farm...</option>
              {farms.map((f: any) => (
                <option key={f.id} value={f.id}>{f.name}</option>
              ))}
            </select>
            <input
              required
              placeholder="Field Name (e.g. Plot C)"
              className="input-field"
              value={fieldForm.name}
              onChange={(e) => setFieldForm({ ...fieldForm, name: e.target.value })}
            />
            <div className="grid grid-cols-2 gap-2">
              <input
                required
                type="number"
                step="0.1"
                placeholder="Area"
                className="input-field"
                value={fieldForm.area}
                onChange={(e) => setFieldForm({ ...fieldForm, area: e.target.value })}
              />
              <input
                type="number"
                step="0.1"
                placeholder="Soil pH"
                className="input-field"
                value={fieldForm.ph_level}
                onChange={(e) => setFieldForm({ ...fieldForm, ph_level: e.target.value })}
              />
            </div>
            <div className="grid grid-cols-2 gap-2">
              <select
                className="input-field"
                value={fieldForm.soil_type}
                onChange={(e) => setFieldForm({ ...fieldForm, soil_type: e.target.value })}
              >
                <option value="loam">Loam</option>
                <option value="black_cotton">Black Cotton</option>
                <option value="alluvial">Alluvial</option>
                <option value="clay">Clay</option>
                <option value="sandy">Sandy</option>
              </select>
              <select
                className="input-field"
                value={fieldForm.irrigation_method}
                onChange={(e) => setFieldForm({ ...fieldForm, irrigation_method: e.target.value })}
              >
                <option value="drip">Drip</option>
                <option value="sprinkler">Sprinkler</option>
                <option value="furrow">Furrow</option>
                <option value="rainfed">Rainfed</option>
              </select>
            </div>
            <button type="submit" disabled={createFieldMut.isPending} className="btn-primary w-full">
              Add Field
            </button>
          </form>

          {/* Start Crop Cycle */}
          <form
            className="card p-5 space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              createCycleMut.mutate(cycleForm);
            }}
          >
            <h2 className="text-sm font-semibold flex items-center gap-2">
              <Sprout className="w-4 h-4 text-[#2F6B3B]" /> Plant Crop Cycle
            </h2>
            <select
              required
              className="input-field"
              value={cycleForm.field}
              onChange={(e) => setCycleForm({ ...cycleForm, field: e.target.value })}
            >
              <option value="">Select Field...</option>
              {fields.map((fld: any) => (
                <option key={fld.id} value={fld.id}>{fld.farm_name} — {fld.name}</option>
              ))}
            </select>
            <select
              required
              className="input-field"
              value={cycleForm.crop}
              onChange={(e) => setCycleForm({ ...cycleForm, crop: e.target.value })}
            >
              <option value="">Select Crop...</option>
              {crops.map((c: any) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="text-[11px] text-[#5A6658]">Sowing Date</label>
                <input
                  type="date"
                  required
                  className="input-field"
                  value={cycleForm.sowing_date}
                  onChange={(e) => setCycleForm({ ...cycleForm, sowing_date: e.target.value })}
                />
              </div>
              <div>
                <label className="text-[11px] text-[#5A6658]">Expected Harvest</label>
                <input
                  type="date"
                  required
                  className="input-field"
                  value={cycleForm.expected_harvest_date}
                  onChange={(e) => setCycleForm({ ...cycleForm, expected_harvest_date: e.target.value })}
                />
              </div>
            </div>
            <button type="submit" disabled={createCycleMut.isPending} className="btn-primary w-full">
              Start Crop Cycle
            </button>
          </form>
        </div>
      )}

      {/* Farms List */}
      <div className="card p-5">
        <h2 className="text-base font-semibold mb-3">Registered Farms ({farms.length})</h2>
        {isLoading ? (
          <p className="text-sm text-[#5A6658]">Loading farms...</p>
        ) : farms.length === 0 ? (
          <p className="text-sm text-[#5A6658]">No farms registered yet.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {farms.map((farm: any) => (
              <div key={farm.id} className="border border-[#E3DFD3] rounded-md p-4 bg-[#FAF8F3]">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-semibold text-[#1F2A1E]">{farm.name}</h3>
                    <p className="text-xs text-[#5A6658]">
                      {farm.location_name}, {farm.region} · {farm.total_area} {farm.area_unit}
                    </p>
                  </div>
                  {canManage && (
                    <button
                      onClick={() => deleteFarmMut.mutate(farm.id)}
                      className="text-red-700 hover:bg-red-50 p-1.5 rounded"
                      aria-label={`Delete ${farm.name}`}
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                </div>
                <div className="mt-2 flex items-center gap-3 text-xs text-[#5A6658]">
                  <span className="flex items-center gap-1">
                    <Droplets className="w-3.5 h-3.5" /> Water: {farm.water_availability}
                  </span>
                  <span>Fields: {farm.fields_count}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Active Crop Cycles Table */}
      <div className="card p-5 overflow-x-auto">
        <h2 className="text-base font-semibold mb-3">Crop Cycles ({cycles.length})</h2>
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-[#5A6658] border-b border-[#E3DFD3]">
            <tr>
              <th className="py-2 pr-4">Crop</th>
              <th className="py-2 pr-4">Farm / Field</th>
              <th className="py-2 pr-4">Sowing</th>
              <th className="py-2 pr-4">Expected Harvest</th>
              <th className="py-2 pr-4">Growth Stage</th>
              <th className="py-2">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E3DFD3]">
            {cycles.map((c: any) => (
              <tr key={c.id}>
                <td className="py-2.5 pr-4 font-medium">{c.crop_name}</td>
                <td className="py-2.5 pr-4 text-xs text-[#5A6658]">{c.farm_name} — {c.field_name}</td>
                <td className="py-2.5 pr-4 text-xs">{c.sowing_date}</td>
                <td className="py-2.5 pr-4 text-xs">{c.expected_harvest_date}</td>
                <td className="py-2.5 pr-4">
                  {canManage ? (
                    <select
                      className="input-field py-1 text-xs"
                      value={c.growth_stage}
                      onChange={(e) => updateStageMut.mutate({ id: c.id, growth_stage: e.target.value })}
                    >
                      <option value="germination">Germination</option>
                      <option value="vegetative">Vegetative</option>
                      <option value="flowering">Flowering</option>
                      <option value="fruiting">Fruiting</option>
                      <option value="maturation">Maturation</option>
                      <option value="harvested">Harvested</option>
                    </select>
                  ) : (
                    <span className="capitalize text-xs">{c.growth_stage}</span>
                  )}
                </td>
                <td className="py-2.5">
                  <span className="px-2 py-0.5 rounded-full text-xs bg-[#EBF3EC] text-[#25572F] capitalize">
                    {c.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
