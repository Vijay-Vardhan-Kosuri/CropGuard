import React from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function ProtectedRoute({
  children,
  requiredPermission,
}: {
  children: React.ReactNode;
  requiredPermission?: string;
}) {
  const { user, loading, hasPermission } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center text-sm text-[#5A6658]">
        Loading CropGuard...
      </div>
    );
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  if (requiredPermission && !hasPermission(requiredPermission)) {
    return (
      <div className="p-8 max-w-xl mx-auto">
        <div className="card p-6 border-amber-300 bg-amber-50">
          <h2 className="text-lg font-semibold text-amber-900">Access Restricted</h2>
          <p className="text-sm text-amber-800 mt-1">
            Your current role does not have permission ({requiredPermission}) to view this module.
          </p>
        </div>
      </div>
    );
  }
  return <>{children}</>;
}
