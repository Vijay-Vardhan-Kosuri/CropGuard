import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Leaf, KeyRound } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { authApi } from "../api/services";

const DEMO_ACCOUNTS = [
  { label: "Farmer", email: "farmer@cropguard.local" },
  { label: "Agronomist", email: "expert@cropguard.local" },
  { label: "Field Officer", email: "officer@cropguard.local" },
  { label: "Admin", email: "admin@cropguard.local" },
  { label: "Super Admin", email: "superadmin@cropguard.local" },
  { label: "Research Analyst", email: "researcher@cropguard.local" },
  { label: "Data Analyst", email: "analyst@cropguard.local" },
  { label: "Auditor", email: "auditor@cropguard.local" },
];

export function LoginPage() {
  const { login } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [showReset, setShowReset] = useState(false);
  const [resetEmail, setResetEmail] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [resetStep, setResetStep] = useState<"request" | "confirm">("request");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email, password);
      showToast("Signed in to CropGuard.");
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.response?.data?.error?.message || "Invalid email or password.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleResetRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await authApi.requestPasswordReset(resetEmail);
      if (res.reset_token_preview) {
        setResetToken(res.reset_token_preview);
      }
      showToast("Reset token issued. Enter your new password below.");
      setResetStep("confirm");
    } catch {
      showToast("Failed to request password reset.", "error");
    }
  };

  const handleResetConfirm = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await authApi.confirmPasswordReset({
        token: resetToken,
        new_password: newPassword,
        new_password_confirm: newPassword,
      });
      showToast("Password updated. You can now sign in.");
      setShowReset(false);
      setResetStep("request");
    } catch (err: any) {
      showToast(err.response?.data?.error?.message || "Reset failed.", "error");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-[#F6F5F0]">
      <div className="w-full max-w-md card p-8">
        <div className="flex items-center gap-2.5 mb-6">
          <div className="p-2 rounded-md bg-[#EBF3EC] text-[#2F6B3B]">
            <Leaf className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-[#1F2A1E]">CropGuard</h1>
            <p className="text-xs text-[#5A6658]">AI-Powered Agriculture Intelligence</p>
          </div>
        </div>

        {!showReset ? (
          <>
            <form onSubmit={handleSubmit} className="space-y-4">
              {error && (
                <div className="p-3 rounded bg-red-50 border border-red-200 text-xs text-red-800" role="alert">
                  {error}
                </div>
              )}
              <div>
                <label className="block text-xs font-medium text-[#3B4739] mb-1" htmlFor="login-email">
                  Email Address
                </label>
                <input
                  id="login-email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="input-field"
                  placeholder="farmer@cropguard.local"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-[#3B4739] mb-1" htmlFor="login-password">
                  Password
                </label>
                <input
                  id="login-password"
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="input-field"
                  placeholder="••••••••"
                />
              </div>
              <button type="submit" disabled={submitting} className="btn-primary w-full">
                {submitting ? "Signing in..." : "Sign In"}
              </button>
            </form>

            <div className="mt-4 flex items-center justify-between text-xs">
              <button
                type="button"
                onClick={() => setShowReset(true)}
                className="text-[#2F6B3B] hover:underline flex items-center gap-1"
              >
                <KeyRound className="w-3.5 h-3.5" /> Forgot password?
              </button>
              <Link to="/register" className="text-[#2F6B3B] font-medium hover:underline">
                Create account
              </Link>
            </div>

            <div className="mt-6 pt-5 border-t border-[#E3DFD3]">
              <p className="text-[11px] font-medium text-[#5A6658] mb-2">
                Quick-Fill Seeded Role Accounts (Password: <code className="bg-[#F2EDE1] px-1 rounded">CropGuard!2026</code>)
              </p>
              <div className="grid grid-cols-2 gap-1.5">
                {DEMO_ACCOUNTS.map((acc) => (
                  <button
                    key={acc.email}
                    type="button"
                    onClick={() => {
                      setEmail(acc.email);
                      setPassword("CropGuard!2026");
                    }}
                    className="text-left px-2.5 py-1.5 rounded border border-[#E3DFD3] hover:bg-[#F2F7F2] text-[11px] text-[#2A3729]"
                  >
                    {acc.label}
                  </button>
                ))}
              </div>
            </div>
          </>
        ) : (
          <div className="space-y-4">
            <h2 className="text-base font-semibold">Reset Password</h2>
            {resetStep === "request" ? (
              <form onSubmit={handleResetRequest} className="space-y-3">
                <input
                  type="email"
                  required
                  value={resetEmail}
                  onChange={(e) => setResetEmail(e.target.value)}
                  className="input-field"
                  placeholder="Enter your account email"
                />
                <div className="flex gap-2">
                  <button type="submit" className="btn-primary flex-1">Send Reset Token</button>
                  <button type="button" onClick={() => setShowReset(false)} className="btn-secondary">Cancel</button>
                </div>
              </form>
            ) : (
              <form onSubmit={handleResetConfirm} className="space-y-3">
                <input
                  type="text"
                  required
                  value={resetToken}
                  onChange={(e) => setResetToken(e.target.value)}
                  className="input-field"
                  placeholder="Reset token"
                />
                <input
                  type="password"
                  required
                  minLength={8}
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  className="input-field"
                  placeholder="New password (min 8 chars)"
                />
                <div className="flex gap-2">
                  <button type="submit" className="btn-primary flex-1">Confirm Reset</button>
                  <button type="button" onClick={() => setShowReset(false)} className="btn-secondary">Cancel</button>
                </div>
              </form>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
