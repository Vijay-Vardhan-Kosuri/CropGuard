import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Search, UserCheck, UserX } from "lucide-react";
import { adminApi } from "../api/services";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export function AdminUsersPage() {
  const { hasPermission } = useAuth();
  const { showToast } = useToast();
  const qc = useQueryClient();
  const [search, setSearch] = useState("");

  const canManageUsers = hasPermission("users.manage");
  const canManageRbac = hasPermission("rbac.manage");

  const { data: usersData, isLoading } = useQuery({
    queryKey: ["admin-users", search],
    queryFn: () => adminApi.users(search),
  });
  const { data: rolesData } = useQuery({ queryKey: ["rbac-roles"], queryFn: adminApi.roles });

  const users = usersData?.results || usersData || [];
  const roles = rolesData?.results || rolesData || [];

  const toggleActiveMut = useMutation({
    mutationFn: ({ id, active }: { id: string; active: boolean }) =>
      active ? adminApi.deactivateUser(id) : adminApi.activateUser(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-users"] });
      showToast("User status updated.");
    },
    onError: (err: any) => showToast(err.response?.data?.error?.message || "Action failed.", "error"),
  });

  const assignRoleMut = useMutation({
    mutationFn: ({ userId, roleCode }: { userId: string; roleCode: string }) =>
      adminApi.assignRole(userId, roleCode, true),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["admin-users"] });
      showToast("Role assigned.");
    },
    onError: (err: any) => showToast(err.response?.data?.error?.message || "Role assignment denied.", "error"),
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Users & Role-Based Access Control</h1>
          <p className="text-sm text-[#5A6658]">Manage platform accounts and 8-tier RBAC role assignments.</p>
        </div>
        <div className="relative w-64">
          <Search className="w-4 h-4 absolute left-3 top-2.5 text-[#5A6658]" />
          <input
            className="input-field pl-9"
            placeholder="Search users..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      <div className="card p-5 overflow-x-auto">
        {isLoading ? (
          <p className="text-sm text-[#5A6658]">Loading users...</p>
        ) : (
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-[#5A6658] border-b border-[#E3DFD3]">
              <tr>
                <th className="py-2 pr-4">Name</th>
                <th className="py-2 pr-4">Email</th>
                <th className="py-2 pr-4">Current Roles</th>
                <th className="py-2 pr-4">Status</th>
                {canManageRbac && <th className="py-2 pr-4">Assign Role</th>}
                {canManageUsers && <th className="py-2">Action</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E3DFD3]">
              {users.map((u: any) => (
                <tr key={u.id}>
                  <td className="py-2.5 pr-4 font-medium">{u.full_name}</td>
                  <td className="py-2.5 pr-4 text-xs text-[#5A6658]">{u.email}</td>
                  <td className="py-2.5 pr-4 text-xs">
                    {(u.roles || []).map((r: string) => (
                      <span key={r} className="inline-block mr-1 px-2 py-0.5 rounded bg-[#EBF3EC] text-[#25572F]">
                        {r}
                      </span>
                    ))}
                  </td>
                  <td className="py-2.5 pr-4 text-xs">
                    {u.is_active ? (
                      <span className="text-[#2F6B3B] font-medium">Active</span>
                    ) : (
                      <span className="text-red-700 font-medium">Inactive</span>
                    )}
                  </td>
                  {canManageRbac && (
                    <td className="py-2.5 pr-4">
                      <select
                        className="input-field py-1 text-xs w-44"
                        defaultValue=""
                        onChange={(e) => {
                          if (e.target.value) assignRoleMut.mutate({ userId: u.id, roleCode: e.target.value });
                        }}
                      >
                        <option value="">Add role...</option>
                        {roles.map((r: any) => (
                          <option key={r.id} value={r.code}>{r.name}</option>
                        ))}
                      </select>
                    </td>
                  )}
                  {canManageUsers && (
                    <td className="py-2.5">
                      <button
                        onClick={() => toggleActiveMut.mutate({ id: u.id, active: u.is_active })}
                        className="btn-secondary py-1 px-2.5 text-xs"
                      >
                        {u.is_active ? <><UserX className="w-3.5 h-3.5" /> Deactivate</> : <><UserCheck className="w-3.5 h-3.5" /> Activate</>}
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
