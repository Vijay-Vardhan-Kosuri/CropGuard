import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search } from "lucide-react";
import { adminApi } from "../api/services";
import type { AuditLogItem } from "../types";

export function AuditLogsPage() {
  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["audit-logs", search, severity],
    queryFn: () =>
      adminApi.auditLogs({
        ...(search ? { search } : {}),
        ...(severity ? { severity } : {}),
      }),
  });
  const logs: AuditLogItem[] = data?.results || data || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Audit Logs</h1>
          <p className="text-sm text-[#5A6658]">Immutable security, RBAC, and operational activity trail.</p>
        </div>
        <div className="flex gap-2">
          <div className="relative w-56">
            <Search className="w-4 h-4 absolute left-3 top-2.5 text-[#5A6658]" />
            <input
              className="input-field pl-9"
              placeholder="Search action or actor..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select className="input-field w-36" value={severity} onChange={(e) => setSeverity(e.target.value)}>
            <option value="">All Severities</option>
            <option value="info">Info</option>
            <option value="warning">Warning</option>
            <option value="critical">Critical</option>
          </select>
        </div>
      </div>

      <div className="card p-5 overflow-x-auto">
        {isLoading ? (
          <p className="text-sm text-[#5A6658]">Loading audit logs...</p>
        ) : (
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-[#5A6658] border-b border-[#E3DFD3]">
              <tr>
                <th className="py-2 pr-4">Timestamp</th>
                <th className="py-2 pr-4">Actor</th>
                <th className="py-2 pr-4">Action</th>
                <th className="py-2 pr-4">Resource</th>
                <th className="py-2 pr-4">Severity</th>
                <th className="py-2">IP</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E3DFD3]">
              {logs.map((log) => (
                <tr key={log.id}>
                  <td className="py-2.5 pr-4 text-xs">{new Date(log.created_at).toLocaleString()}</td>
                  <td className="py-2.5 pr-4 text-xs">{log.actor_email || "system"}</td>
                  <td className="py-2.5 pr-4 font-mono text-xs">{log.action}</td>
                  <td className="py-2.5 pr-4 text-xs">{log.resource_type}</td>
                  <td className="py-2.5 pr-4">
                    <span
                      className={`px-2 py-0.5 rounded text-xs uppercase ${
                        log.severity === "warning"
                          ? "bg-amber-100 text-amber-900"
                          : log.severity === "critical"
                          ? "bg-red-100 text-red-900"
                          : "bg-[#EBF3EC] text-[#25572F]"
                      }`}
                    >
                      {log.severity}
                    </span>
                  </td>
                  <td className="py-2.5 text-xs text-[#5A6658]">{log.ip_address || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
