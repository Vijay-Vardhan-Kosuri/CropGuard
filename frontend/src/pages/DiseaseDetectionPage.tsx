import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Upload, FileDown, CheckCircle2, AlertTriangle, Info } from "lucide-react";
import { diseaseApi, farmsApi } from "../api/services";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import type { DiseasePrediction } from "../types";

const CROPS = ["Rice", "Wheat", "Maize", "Cotton", "Tomato", "Potato", "Chilli", "Groundnut", "Soybean", "Sugarcane"];

export function DiseaseDetectionPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const qc = useQueryClient();

  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string>("");
  const [cropName, setCropName] = useState("Tomato");
  const [fieldId, setFieldId] = useState("");
  const [latestResult, setLatestResult] = useState<DiseasePrediction | null>(null);
  const [reviewTarget, setReviewTarget] = useState<DiseasePrediction | null>(null);
  const [reviewNotes, setReviewNotes] = useState("");
  const [confirmedDisease, setConfirmedDisease] = useState("");
  const [isAiCorrect, setIsAiCorrect] = useState(true);

  const canAnalyze = hasPermission("disease.analyze");
  const canReview = hasPermission("disease.review");

  const { data: historyData, isLoading } = useQuery({
    queryKey: ["disease-history"],
    queryFn: () => diseaseApi.history(),
  });
  const { data: fieldsData } = useQuery({ queryKey: ["fields"], queryFn: farmsApi.listFields });

  const history: DiseasePrediction[] = historyData?.results || historyData || [];
  const fields = fieldsData?.results || fieldsData || [];

  const analyzeMut = useMutation({
    mutationFn: diseaseApi.analyze,
    onSuccess: (res) => {
      setLatestResult(res.prediction);
      qc.invalidateQueries({ queryKey: ["disease-history"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
      showToast("Crop image analyzed.");
    },
    onError: (err: any) => {
      showToast(err.response?.data?.error?.message || "Image analysis failed.", "error");
    },
  });

  const reviewMut = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Record<string, unknown> }) =>
      diseaseApi.expertReview(id, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["disease-history"] });
      setReviewTarget(null);
      showToast("Expert review recorded.");
    },
  });

  const handleFileChange = (selected: File | null) => {
    if (!selected) return;
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
  };

  const handleAnalyze = (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      showToast("Please select a crop photograph first.", "error");
      return;
    }
    const fd = new FormData();
    fd.append("image", file);
    fd.append("crop_name", cropName);
    if (fieldId) fd.append("field_id", fieldId);
    analyzeMut.mutate(fd);
  };

  const handleDownloadPdf = async (id: string) => {
    try {
      const blob = await diseaseApi.downloadReportPdf(id);
      const url = URL.createObjectURL(new Blob([blob], { type: "application/pdf" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = `cropguard-diagnosis-${id}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      showToast("Could not download PDF report.", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">AI Plant Disease Detection</h1>
        <p className="text-sm text-[#5A6658]">
          Upload leaf, stem, or fruit photographs (JPG, PNG, WebP) for ML disease screening.
        </p>
      </div>

      {canAnalyze && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form onSubmit={handleAnalyze} className="card p-6 space-y-4">
            <label
              htmlFor="leaf-upload"
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                handleFileChange(e.dataTransfer.files?.[0] || null);
              }}
              className="flex flex-col items-center justify-center border-2 border-dashed border-[#C7C0AE] rounded-lg p-6 cursor-pointer hover:bg-[#FAF8F3] text-center"
            >
              {preview ? (
                <img src={preview} alt="Uploaded crop preview" className="max-h-48 rounded object-contain mb-2" />
              ) : (
                <Upload className="w-8 h-8 text-[#2F6B3B] mb-2" />
              )}
              <span className="text-sm font-medium">
                {file ? file.name : "Drag & drop crop photograph or click to browse"}
              </span>
              <span className="text-xs text-[#5A6658] mt-1">JPG, JPEG, PNG, WebP up to 10 MB</span>
              <input
                id="leaf-upload"
                type="file"
                accept=".jpg,.jpeg,.png,.webp"
                className="hidden"
                onChange={(e) => handleFileChange(e.target.files?.[0] || null)}
              />
            </label>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium mb-1">Crop Type</label>
                <select className="input-field" value={cropName} onChange={(e) => setCropName(e.target.value)}>
                  {CROPS.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium mb-1">Field (Optional)</label>
                <select className="input-field" value={fieldId} onChange={(e) => setFieldId(e.target.value)}>
                  <option value="">Not linked to field</option>
                  {fields.map((f: any) => (
                    <option key={f.id} value={f.id}>{f.farm_name} — {f.name}</option>
                  ))}
                </select>
              </div>
            </div>

            <button type="submit" disabled={analyzeMut.isPending} className="btn-primary w-full">
              {analyzeMut.isPending ? "Running ML Inference..." : "Analyze Crop Photograph"}
            </button>
          </form>

          {/* Latest Analysis Result */}
          <div className="card p-6">
            <h2 className="text-base font-semibold mb-3">Screening Result</h2>
            {!latestResult ? (
              <div className="text-sm text-[#5A6658] py-12 text-center">
                Upload an image and click Analyze to view AI classification, confidence score, and severity.
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="text-xs text-[#5A6658]">{latestResult.crop_name}</div>
                    <div className="text-xl font-bold">{latestResult.disease_name}</div>
                  </div>
                  <span
                    className={`px-2.5 py-1 rounded-full text-xs font-medium ${
                      latestResult.is_healthy
                        ? "bg-[#EBF3EC] text-[#25572F]"
                        : latestResult.is_uncertain
                        ? "bg-amber-100 text-amber-900"
                        : "bg-red-100 text-red-900"
                    }`}
                  >
                    {latestResult.is_healthy ? "Healthy" : latestResult.is_uncertain ? "Uncertain" : `Severity: ${latestResult.severity}`}
                  </span>
                </div>

                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span>Model Confidence</span>
                    <span className="font-semibold">{(latestResult.confidence_score * 100).toFixed(1)}%</span>
                  </div>
                  <div className="w-full h-2.5 bg-[#E3DFD3] rounded-full overflow-hidden">
                    <div
                      className="h-full bg-[#2F6B3B]"
                      style={{ width: `${Math.min(100, latestResult.confidence_score * 100)}%` }}
                    />
                  </div>
                </div>

                <div className="p-3 rounded bg-[#FAF8F3] border border-[#E3DFD3] text-xs text-[#4A5548] flex gap-2">
                  <Info className="w-4 h-4 shrink-0 text-[#2F6B3B]" />
                  <span>{latestResult.disclaimer || "AI-assisted screening only; consult an agronomist for confirmation."}</span>
                </div>

                <button onClick={() => handleDownloadPdf(latestResult.id)} className="btn-secondary w-full">
                  <FileDown className="w-4 h-4" /> Download PDF Diagnosis Report
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {/* History Table */}
      <div className="card p-5 overflow-x-auto">
        <h2 className="text-base font-semibold mb-3">Detection History</h2>
        {isLoading ? (
          <p className="text-sm text-[#5A6658]">Loading detection history...</p>
        ) : history.length === 0 ? (
          <p className="text-sm text-[#5A6658]">No disease scans found.</p>
        ) : (
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-[#5A6658] border-b border-[#E3DFD3]">
              <tr>
                <th className="py-2 pr-4">Crop</th>
                <th className="py-2 pr-4">Diagnosis</th>
                <th className="py-2 pr-4">Confidence</th>
                <th className="py-2 pr-4">Severity</th>
                <th className="py-2 pr-4">Review Status</th>
                <th className="py-2">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E3DFD3]">
              {history.map((item) => (
                <tr key={item.id}>
                  <td className="py-2.5 pr-4 font-medium">{item.crop_name}</td>
                  <td className="py-2.5 pr-4">{item.disease_name}</td>
                  <td className="py-2.5 pr-4">{(item.confidence_score * 100).toFixed(1)}%</td>
                  <td className="py-2.5 pr-4 capitalize">{item.severity}</td>
                  <td className="py-2.5 pr-4">
                    <span className="inline-flex items-center gap-1 text-xs capitalize">
                      {item.review_status === "validated" ? (
                        <CheckCircle2 className="w-3.5 h-3.5 text-[#2F6B3B]" />
                      ) : (
                        <AlertTriangle className="w-3.5 h-3.5 text-amber-600" />
                      )}
                      {item.review_status.replace(/_/g, " ")}
                    </span>
                  </td>
                  <td className="py-2.5 flex gap-2">
                    <button onClick={() => handleDownloadPdf(item.id)} className="btn-secondary py-1 px-2.5 text-xs">
                      PDF
                    </button>
                    {canReview && (
                      <button
                        onClick={() => {
                          setReviewTarget(item);
                          setConfirmedDisease(item.disease_name);
                          setReviewNotes("");
                        }}
                        className="btn-primary py-1 px-2.5 text-xs"
                      >
                        Review
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Expert Review Modal */}
      {reviewTarget && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <form
            className="card p-6 max-w-md w-full space-y-4"
            onSubmit={(e) => {
              e.preventDefault();
              reviewMut.mutate({
                id: reviewTarget.id,
                data: {
                  is_ai_correct: isAiCorrect,
                  confirmed_disease_name: confirmedDisease,
                  confirmed_severity: reviewTarget.severity === "unknown" ? "moderate" : reviewTarget.severity,
                  notes: reviewNotes,
                },
              });
            }}
          >
            <h3 className="text-base font-semibold">Expert Diagnosis Review ({reviewTarget.crop_name})</h3>
            <label className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={isAiCorrect} onChange={(e) => setIsAiCorrect(e.target.checked)} />
              AI prediction ({reviewTarget.disease_name}) is accurate
            </label>
            <div>
              <label className="block text-xs font-medium mb-1">Confirmed Disease Name</label>
              <input
                required
                className="input-field"
                value={confirmedDisease}
                onChange={(e) => setConfirmedDisease(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Agronomist Notes</label>
              <textarea
                required
                rows={3}
                className="input-field"
                value={reviewNotes}
                onChange={(e) => setReviewNotes(e.target.value)}
                placeholder="Clinical observations and next steps..."
              />
            </div>
            <div className="flex gap-2 justify-end">
              <button type="button" onClick={() => setReviewTarget(null)} className="btn-secondary">Cancel</button>
              <button type="submit" disabled={reviewMut.isPending} className="btn-primary">Submit Review</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
