import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ShieldCheck, Check, X, AlertCircle } from "lucide-react";
import { recommendationsApi } from "../api/services";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import type { PreventiveRecommendation } from "../types";

export function RecommendationsPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const qc = useQueryClient();
  const canPublish = hasPermission("recommendations.publish");

  const [statusFilter, setStatusFilter] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["recommendations", statusFilter],
    queryFn: () => recommendationsApi.list(statusFilter ? { approval_status: statusFilter } : undefined),
  });
  const recs: PreventiveRecommendation[] = data?.results || data || [];

  const approveMut = useMutation({
    mutationFn: ({ id, notes }: { id: string; notes: string }) => recommendationsApi.approve(id, notes),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["recommendations"] });
      showToast("Recommendation approved and marked Expert-Verified.");
    },
  });

  const rejectMut = useMutation({
    mutationFn: ({ id, notes }: { id: string; notes: string }) => recommendationsApi.reject(id, notes),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["recommendations"] });
      showToast("Recommendation rejected.");
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Preventive Recommendations</h1>
          <p className="text-sm text-[#5A6658]">
            Distinguishes AI-generated screening guidance from expert-verified agricultural recommendations.
          </p>
        </div>
        <select
          className="input-field w-52"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All Statuses</option>
          <option value="pending_approval">Pending Approval</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
        </select>
      </div>

      {isLoading ? (
        <p className="text-sm text-[#5A6658]">Loading recommendations...</p>
      ) : recs.length === 0 ? (
        <div className="card p-8 text-center text-sm text-[#5A6658]">
          No recommendations yet. Analyze a crop photograph to generate preventive guidance.
        </div>
      ) : (
        <div className="space-y-4">
          {recs.map((rec) => (
            <div key={rec.id} className="card p-5 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-base font-semibold">{rec.crop_name} — {rec.disease_name}</h2>
                    <span
                      className={`px-2 py-0.5 rounded text-xs font-medium ${
                        rec.source_type === "expert_verified"
                          ? "bg-[#EBF3EC] text-[#25572F]"
                          : "bg-[#EEF0E4] text-[#546133]"
                      }`}
                    >
                      {rec.source_type === "expert_verified" ? "Expert-Verified" : "AI-Generated"}
                    </span>
                  </div>
                  <p className="text-xs text-[#5A6658] mt-0.5">
                    Status: <span className="capitalize font-medium">{rec.approval_status.replace(/_/g, " ")}</span>
                    {rec.approved_by_name && ` · Verified by ${rec.approved_by_name}`}
                  </p>
                </div>

                {canPublish && rec.approval_status === "pending_approval" && (
                  <div className="flex gap-2">
                    <button
                      onClick={() => approveMut.mutate({ id: rec.id, notes: "Verified by agronomist" })}
                      className="btn-primary py-1.5 px-3 text-xs"
                    >
                      <Check className="w-3.5 h-3.5" /> Approve
                    </button>
                    <button
                      onClick={() => rejectMut.mutate({ id: rec.id, notes: "Requires re-evaluation" })}
                      className="btn-secondary py-1.5 px-3 text-xs text-red-700"
                    >
                      <X className="w-3.5 h-3.5" /> Reject
                    </button>
                  </div>
                )}
              </div>

              <p className="text-sm text-[#2A3729]">{rec.summary}</p>

              {rec.preventive_actions?.length > 0 && (
                <div>
                  <div className="text-xs font-semibold text-[#3B4739] mb-1">Preventive & Cultural Actions:</div>
                  <ul className="list-disc pl-5 text-xs text-[#4A5548] space-y-1">
                    {rec.preventive_actions.map((act, i) => (
                      <li key={i}>{act}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="p-3 rounded bg-amber-50 border border-amber-200 text-xs text-amber-900 flex gap-2">
                <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{rec.safety_precautions}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
