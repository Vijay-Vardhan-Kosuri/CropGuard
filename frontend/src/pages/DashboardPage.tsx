import { useQuery } from "@tanstack/react-query";
import {
  Sprout,
  ScanSearch,
  CloudSun,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  Users,
  ShieldAlert,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { Link } from "react-router-dom";
import { dashboardApi } from "../api/services";

export function DashboardPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["dashboard"],
    queryFn: dashboardApi.getDashboard,
  });

  if (isLoading) return <div className="p-6 text-sm text-[#5A6658]">Loading dashboard metrics...</div>;
  if (error || !data) {
    return (
      <div className="card p-6 border-red-200 bg-red-50 text-sm text-red-800">
        Unable to load dashboard data. Please verify backend connectivity.
      </div>
    );
  }

  const s = data.summary || {};
  const w = data.weather_summary || {};
  const diseaseChart = (data.charts?.disease_distribution || []).map((d: any) => ({
    name: d.disease_name,
    count: d.count,
  }));
  const cropChart = (data.charts?.crop_distribution || []).map((c: any) => ({
    name: c.crop__name,
    count: c.count,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#1F2A1E]">
            {data.role?.replace(/_/g, " ").replace(/\b\w/g, (l: string) => l.toUpperCase())} Dashboard
          </h1>
          <p className="text-sm text-[#5A6658]">
            Scope: <span className="font-medium capitalize">{data.scope}</span> live agricultural records
          </p>
        </div>
        <div className="flex gap-2">
          <Link to="/disease-detection" className="btn-primary">
            <ScanSearch className="w-4 h-4" /> Analyze Crop Leaf
          </Link>
          <Link to="/yield-prediction" className="btn-secondary">
            <TrendingUp className="w-4 h-4" /> Predict Yield
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="card p-5">
          <div className="flex items-center justify-between text-xs text-[#5A6658]">
            <span>Registered Farms</span>
            <Sprout className="w-4 h-4 text-[#2F6B3B]" />
          </div>
          <div className="text-2xl font-bold mt-2">{s.total_farms ?? 0}</div>
          <div className="text-xs text-[#5A6658] mt-1">{s.total_cultivated_area ?? 0} ha total area</div>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between text-xs text-[#5A6658]">
            <span>Disease Analyses</span>
            <ScanSearch className="w-4 h-4 text-[#6B7B42]" />
          </div>
          <div className="text-2xl font-bold mt-2">{s.total_disease_analyses ?? 0}</div>
          <div className="text-xs text-[#5A6658] mt-1">
            {s.healthy_scans ?? 0} healthy · {s.diseased_scans ?? 0} diseased
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between text-xs text-[#5A6658]">
            <span>Pending Reviews</span>
            <AlertTriangle className="w-4 h-4 text-amber-600" />
          </div>
          <div className="text-2xl font-bold mt-2">{s.pending_expert_reviews ?? 0}</div>
          <div className="text-xs text-[#5A6658] mt-1">
            {s.pending_recommendation_approvals ?? 0} recommendations awaiting approval
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between text-xs text-[#5A6658]">
            <span>Weather ({w.location_name || "Local"})</span>
            <CloudSun className="w-4 h-4 text-[#2F6B3B]" />
          </div>
          <div className="text-2xl font-bold mt-2">{w.temperature_c ?? "--"}°C</div>
          <div className="text-xs text-[#5A6658] mt-1">
            RH {w.humidity_pct ?? "--"}% · {w.is_stale ? "Cached/Baseline" : "Live"}
          </div>
        </div>
      </div>

      {/* Admin Metrics if authorized */}
      {data.admin_metrics && (
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
          <div className="card p-4 bg-[#FAF8F3]">
            <div className="flex items-center gap-2 text-xs text-[#5A6658]">
              <Users className="w-4 h-4" /> Total Users
            </div>
            <div className="text-xl font-bold mt-1">{data.admin_metrics.total_users}</div>
          </div>
          <div className="card p-4 bg-[#FAF8F3]">
            <div className="flex items-center gap-2 text-xs text-[#5A6658]">
              <CheckCircle2 className="w-4 h-4 text-[#2F6B3B]" /> Active Users
            </div>
            <div className="text-xl font-bold mt-1">{data.admin_metrics.active_users}</div>
          </div>
          <div className="card p-4 bg-[#FAF8F3]">
            <div className="flex items-center gap-2 text-xs text-[#5A6658]">
              <Sprout className="w-4 h-4" /> Field Inspections
            </div>
            <div className="text-xl font-bold mt-1">{data.admin_metrics.field_inspections}</div>
          </div>
          <div className="card p-4 bg-[#FAF8F3]">
            <div className="flex items-center gap-2 text-xs text-[#5A6658]">
              <ShieldAlert className="w-4 h-4" /> Audit Events
            </div>
            <div className="text-xl font-bold mt-1">{data.admin_metrics.audit_events_count}</div>
          </div>
        </div>
      )}

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h2 className="text-sm font-semibold mb-4">Disease Distribution</h2>
          {diseaseChart.length === 0 ? (
            <div className="h-56 flex items-center justify-center text-xs text-[#5A6658]">
              No disease scans recorded yet. Upload a crop image to begin.
            </div>
          ) : (
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={diseaseChart}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E3DFD3" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2F6B3B" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="card p-5">
          <h2 className="text-sm font-semibold mb-4">Active Crop Distribution</h2>
          {cropChart.length === 0 ? (
            <div className="h-56 flex items-center justify-center text-xs text-[#5A6658]">
              No crop cycles registered yet.
            </div>
          ) : (
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={cropChart}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E3DFD3" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#6B7B42" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
