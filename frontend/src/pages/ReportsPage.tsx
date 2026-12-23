import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Download } from "lucide-react";
import { reportsApi } from "../api/services";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export function ReportsPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const canExport = hasPermission("reports.export");

  const [reportType, setReportType] = useState<"disease" | "yield" | "farm">("disease");
  const [cropFilter, setCropFilter] = useState("");

  const { data: overview } = useQuery({ queryKey: ["reports-overview"], queryFn: reportsApi.overview });
  const { data: diseaseReport } = useQuery({
    queryKey: ["report-disease", cropFilter],
    queryFn: () => reportsApi.disease(cropFilter ? { crop: cropFilter } : undefined),
  });
  const { data: yieldReport } = useQuery({
    queryKey: ["report-yield", cropFilter],
    queryFn: () => reportsApi.yield(cropFilter ? { crop: cropFilter } : undefined),
  });

  const handleExport = async (format: "csv" | "pdf") => {
    try {
      const blob = await reportsApi.exportFile(reportType, format, cropFilter ? { crop: cropFilter } : undefined);
      const url = URL.createObjectURL(new Blob([blob]));
      const a = document.createElement("a");
      a.href = url;
      a.download = `cropguard-${reportType}-report.${format}`;
      a.click();
      URL.revokeObjectURL(url);
      showToast(`Exported ${reportType} report as ${format.toUpperCase()}.`);
    } catch {
      showToast("Export failed or not permitted.", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Reports & Analytics</h1>
          <p className="text-sm text-[#5A6658]">Aggregated agricultural performance reports from live records.</p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select className="input-field w-40" value={reportType} onChange={(e) => setReportType(e.target.value as any)}>
            <option value="disease">Disease Report</option>
            <option value="yield">Yield Report</option>
            <option value="farm">Farm Report</option>
          </select>
          <input
            className="input-field w-36"
            placeholder="Filter by crop..."
            value={cropFilter}
            onChange={(e) => setCropFilter(e.target.value)}
          />
          {canExport && (
            <>
              <button onClick={() => handleExport("csv")} className="btn-secondary">
                <Download className="w-4 h-4" /> Export CSV
              </button>
              <button onClick={() => handleExport("pdf")} className="btn-primary">
                <Download className="w-4 h-4" /> Export PDF
              </button>
            </>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {(overview?.available_reports || []).map((rep: any) => (
          <div key={rep.id} className="card p-5">
            <div className="text-xs text-[#5A6658]">{rep.name}</div>
            <div className="text-2xl font-bold mt-1">{rep.count} records</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h2 className="text-base font-semibold mb-3">Disease Summary ({diseaseReport?.total_records ?? 0})</h2>
          <div className="space-y-2 text-sm">
            {(diseaseReport?.summary || []).map((row: any, i: number) => (
              <div key={i} className="flex justify-between py-1.5 border-b border-[#E3DFD3]">
                <span>{row.crop_name} — {row.disease_name}</span>
                <span className="font-medium">{row.count} scans ({((row.avg_conf || 0) * 100).toFixed(0)}% avg)</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-5">
          <h2 className="text-base font-semibold mb-3">Yield Summary ({yieldReport?.total_records ?? 0})</h2>
          <div className="space-y-2 text-sm">
            {(yieldReport?.by_crop || []).map((row: any, i: number) => (
              <div key={i} className="flex justify-between py-1.5 border-b border-[#E3DFD3]">
                <span>{row.crop_name}</span>
                <span className="font-medium">{Math.round(row.avg_yield_kg_ha || 0).toLocaleString()} kg/ha avg</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
