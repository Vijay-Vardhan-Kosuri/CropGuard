import React, { createContext, useContext, useEffect, useState } from "react";
import { authApi } from "../api/services";
import type { User } from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (payload: Record<string, unknown>) => Promise<User>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
  hasPermission: (code: string) => boolean;
  hasRole: (code: string) => boolean;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshProfile = async () => {
    const token = localStorage.getItem("cropguard_access_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const profile = await authApi.profile();
      setUser(profile);
    } catch {
      localStorage.removeItem("cropguard_access_token");
      localStorage.removeItem("cropguard_refresh_token");
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshProfile();
  }, []);

  const login = async (email: string, password: string) => {
    const res = await authApi.login(email, password);
    localStorage.setItem("cropguard_access_token", res.tokens.access);
    localStorage.setItem("cropguard_refresh_token", res.tokens.refresh);
    setUser(res.user);
    return res.user;
  };

  const register = async (payload: Record<string, unknown>) => {
    const res = await authApi.register(payload);
    localStorage.setItem("cropguard_access_token", res.tokens.access);
    localStorage.setItem("cropguard_refresh_token", res.tokens.refresh);
    setUser(res.user);
    return res.user;
  };

  const logout = async () => {
    try {
      const refresh = localStorage.getItem("cropguard_refresh_token");
      await authApi.logout(refresh);
    } catch {
      // ignore logout error
    } finally {
      localStorage.removeItem("cropguard_access_token");
      localStorage.removeItem("cropguard_refresh_token");
      setUser(null);
    }
  };

  const hasPermission = (code: string) => {
    if (!user) return false;
    if (user.roles?.includes("super_admin")) return true;
    return user.permissions?.includes(code) ?? false;
  };

  const hasRole = (code: string) => user?.roles?.includes(code) ?? false;

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, logout, refreshProfile, hasPermission, hasRole }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
