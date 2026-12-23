import React, { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  LayoutDashboard,
  Sprout,
  ScanSearch,
  ShieldCheck,
  CloudSun,
  TrendingUp,
  Bell,
  FileBarChart2,
  BookOpen,
  Users,
  ClipboardList,
  UserCircle,
  LogOut,
  Menu,
  X,
  Leaf,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

export function Layout({ children }: { children: React.ReactNode }) {
  const { user, logout, hasPermission } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const navItems = [
    { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard, show: true },
    { to: "/farms", label: "Farms & Crops", icon: Sprout, show: hasPermission("farms.view_own") || hasPermission("farms.view_all") },
    { to: "/disease-detection", label: "Disease Detection", icon: ScanSearch, show: hasPermission("disease.analyze") || hasPermission("disease.view_all") || hasPermission("disease.view_own") },
    { to: "/recommendations", label: "Recommendations", icon: ShieldCheck, show: hasPermission("recommendations.view") },
    { to: "/weather", label: "Weather Intelligence", icon: CloudSun, show: hasPermission("weather.view") },
    { to: "/yield-prediction", label: "Yield Prediction", icon: TrendingUp, show: hasPermission("yield.predict") || hasPermission("yield.view_all") || hasPermission("yield.view_own") },
    { to: "/reports", label: "Reports & Analytics", icon: FileBarChart2, show: hasPermission("reports.view") },
    { to: "/knowledge", label: "Knowledge Center", icon: BookOpen, show: hasPermission("knowledge.view") },
    { to: "/notifications", label: "Notifications", icon: Bell, show: true },
    { to: "/admin/users", label: "Users & RBAC", icon: Users, show: hasPermission("users.view") || hasPermission("rbac.view") },
    { to: "/admin/audit-logs", label: "Audit Logs", icon: ClipboardList, show: hasPermission("audit.view") },
    { to: "/profile", label: "Profile & Security", icon: UserCircle, show: true },
  ].filter((item) => item.show);

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const roleBadge = user?.roles?.[0]?.replace(/_/g, " ") || "member";

  return (
    <div className="min-h-screen flex bg-[#F6F5F0]">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 bg-[#1C2B1E] text-[#E9ECE6] flex flex-col transition-transform lg:static lg:translate-x-0 ${
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between px-5 py-4 border-b border-[#2D4030]">
          <Link to="/dashboard" className="flex items-center gap-2.5 font-semibold text-lg tracking-tight text-white">
            <Leaf className="w-6 h-6 text-[#8BC34A]" />
            <span>CropGuard</span>
          </Link>
          <button className="lg:hidden text-white" onClick={() => setMobileOpen(false)} aria-label="Close navigation">
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1" aria-label="Main navigation">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setMobileOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-md text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-[#2F6B3B] text-white"
                      : "text-[#C7D0C4] hover:bg-[#273A29] hover:text-white"
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="p-4 border-t border-[#2D4030] text-xs">
          <div className="font-medium text-white truncate">{user?.full_name}</div>
          <div className="text-[#9DB099] capitalize mt-0.5">{roleBadge}</div>
          <button
            onClick={handleLogout}
            className="mt-3 w-full flex items-center justify-center gap-2 px-3 py-2 rounded bg-[#2A3D2C] hover:bg-[#354E38] text-white text-xs font-medium"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="bg-white border-b border-[#E3DFD3] px-4 lg:px-8 py-3 flex items-center justify-between">
          <button
            className="lg:hidden p-2 rounded-md border border-[#D4CFC0]"
            onClick={() => setMobileOpen(true)}
            aria-label="Open navigation"
          >
            <Menu className="w-5 h-5" />
          </button>
          <div className="text-sm text-[#5A6658]">
            Location: <span className="font-medium text-[#1F2A1E]">{user?.preferred_location || "Not set"}</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/notifications" className="btn-secondary text-xs py-1.5 px-3">
              <Bell className="w-3.5 h-3.5" />
              Alerts
            </Link>
          </div>
        </header>
        <main className="flex-1 p-4 lg:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
