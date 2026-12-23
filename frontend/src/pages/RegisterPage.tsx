import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Leaf } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";

export function RegisterPage() {
  const { register } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    preferred_location: "Pune,IN",
    region: "Western Maharashtra",
    role: "farmer",
    password: "",
    password_confirm: "",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (form.password !== form.password_confirm) {
      setError("Passwords do not match.");
      return;
    }
    setSubmitting(true);
    try {
      await register(form);
      showToast("Account created successfully.");
      navigate("/dashboard");
    } catch (err: any) {
      const details = err.response?.data?.error?.details;
      setError(
        typeof details === "object"
          ? Object.values(details).flat().join(" ")
          : err.response?.data?.error?.message || "Registration failed."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-[#F6F5F0]">
      <div className="w-full max-w-lg card p-8">
        <div className="flex items-center gap-2.5 mb-6">
          <div className="p-2 rounded-md bg-[#EBF3EC] text-[#2F6B3B]">
            <Leaf className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold">Join CropGuard</h1>
            <p className="text-xs text-[#5A6658]">Create your agricultural account</p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {error && (
            <div className="p-3 rounded bg-red-50 border border-red-200 text-xs text-red-800" role="alert">
              {error}
            </div>
          )}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Full Name</label>
              <input
                required
                className="input-field"
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Email</label>
              <input
                type="email"
                required
                className="input-field"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Phone</label>
              <input
                className="input-field"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Role</label>
              <select
                className="input-field"
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value })}
              >
                <option value="farmer">Farmer</option>
                <option value="agricultural_expert">Agricultural Expert</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Preferred Location</label>
              <input
                className="input-field"
                value={form.preferred_location}
                onChange={(e) => setForm({ ...form, preferred_location: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Region</label>
              <input
                className="input-field"
                value={form.region}
                onChange={(e) => setForm({ ...form, region: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Password</label>
              <input
                type="password"
                required
                minLength={8}
                className="input-field"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Confirm Password</label>
              <input
                type="password"
                required
                minLength={8}
                className="input-field"
                value={form.password_confirm}
                onChange={(e) => setForm({ ...form, password_confirm: e.target.value })}
              />
            </div>
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full">
            {submitting ? "Creating Account..." : "Register"}
          </button>
        </form>
        <p className="mt-4 text-center text-xs text-[#5A6658]">
          Already registered?{" "}
          <Link to="/login" className="text-[#2F6B3B] font-medium hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
