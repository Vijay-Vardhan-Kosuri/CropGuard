import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { authApi } from "../api/services";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export function ProfilePage() {
  const { user, refreshProfile } = useAuth();
  const { showToast } = useToast();

  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [location, setLocation] = useState(user?.preferred_location || "");
  const [region, setRegion] = useState(user?.region || "");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const { data: loginHistory } = useQuery({ queryKey: ["login-history"], queryFn: authApi.loginHistory });
  const historyRows = loginHistory?.results || loginHistory || [];

  const handleProfileSave = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await authApi.updateProfile({ full_name: fullName, phone, preferred_location: location, region });
      await refreshProfile();
      showToast("Profile updated.");
    } catch {
      showToast("Could not update profile.", "error");
    }
  };

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
        new_password_confirm: confirmPassword,
      });
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
      showToast("Password changed successfully.");
    } catch (err: any) {
      showToast(err.response?.data?.error?.message || "Password change failed.", "error");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Profile & Account Security</h1>
        <p className="text-sm text-[#5A6658]">Manage personal farming details, password, and login history.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <form onSubmit={handleProfileSave} className="card p-6 space-y-4">
          <h2 className="text-base font-semibold">Personal & Farming Profile</h2>
          <div>
            <label className="block text-xs font-medium mb-1">Full Name</label>
            <input className="input-field" value={fullName} onChange={(e) => setFullName(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Phone</label>
            <input className="input-field" value={phone} onChange={(e) => setPhone(e.target.value)} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Preferred Location</label>
              <input className="input-field" value={location} onChange={(e) => setLocation(e.target.value)} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Region</label>
              <input className="input-field" value={region} onChange={(e) => setRegion(e.target.value)} />
            </div>
          </div>
          <button type="submit" className="btn-primary">Save Profile</button>
        </form>

        <form onSubmit={handlePasswordChange} className="card p-6 space-y-4">
          <h2 className="text-base font-semibold">Change Password</h2>
          <div>
            <label className="block text-xs font-medium mb-1">Current Password</label>
            <input type="password" required className="input-field" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">New Password</label>
            <input type="password" required minLength={8} className="input-field" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Confirm New Password</label>
            <input type="password" required minLength={8} className="input-field" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} />
          </div>
          <button type="submit" className="btn-primary">Update Password</button>
        </form>
      </div>

      <div className="card p-5 overflow-x-auto">
        <h2 className="text-base font-semibold mb-3">Recent Login History</h2>
        <table className="w-full text-sm text-left">
          <thead className="text-xs text-[#5A6658] border-b border-[#E3DFD3]">
            <tr>
              <th className="py-2 pr-4">Date</th>
              <th className="py-2 pr-4">IP Address</th>
              <th className="py-2">Outcome</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E3DFD3]">
            {historyRows.slice(0, 10).map((row: any) => (
              <tr key={row.id}>
                <td className="py-2 pr-4 text-xs">{new Date(row.created_at).toLocaleString()}</td>
                <td className="py-2 pr-4 text-xs">{row.ip_address || "-"}</td>
                <td className="py-2 text-xs">
                  {row.success ? <span className="text-[#2F6B3B]">Success</span> : <span className="text-red-700">Failed</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
