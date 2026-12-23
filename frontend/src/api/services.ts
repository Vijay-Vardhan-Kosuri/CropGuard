import { apiClient } from "./client";

export const authApi = {
  login: (email: string, password: string) =>
    apiClient.post("/auth/login/", { email, password }).then((r) => r.data),
  register: (payload: Record<string, unknown>) =>
    apiClient.post("/auth/register/", payload).then((r) => r.data),
  logout: (refresh?: string | null) =>
    apiClient.post("/auth/logout/", { refresh }).then((r) => r.data),
  profile: () => apiClient.get("/auth/profile/").then((r) => r.data),
  updateProfile: (payload: FormData | Record<string, unknown>) =>
    apiClient
      .patch("/auth/profile/", payload, {
        headers: payload instanceof FormData ? { "Content-Type": "multipart/form-data" } : undefined,
      })
      .then((r) => r.data),
  changePassword: (payload: Record<string, string>) =>
    apiClient.post("/auth/change-password/", payload).then((r) => r.data),
  requestPasswordReset: (email: string) =>
    apiClient.post("/auth/password-reset/?debug=1", { email }).then((r) => r.data),
  confirmPasswordReset: (payload: Record<string, string>) =>
    apiClient.post("/auth/password-reset/confirm/", payload).then((r) => r.data),
  loginHistory: () => apiClient.get("/auth/login-history/").then((r) => r.data),
  sessions: () => apiClient.get("/auth/sessions/").then((r) => r.data),
  revokeSessions: () => apiClient.delete("/auth/sessions/").then((r) => r.data),
};

export const dashboardApi = {
  getDashboard: () => apiClient.get("/dashboard/").then((r) => r.data),
};

export const farmsApi = {
  listFarms: () => apiClient.get("/farms/").then((r) => r.data),
  createFarm: (data: Record<string, unknown>) => apiClient.post("/farms/", data).then((r) => r.data),
  deleteFarm: (id: string) => apiClient.delete(`/farms/${id}/`),
  listFields: () => apiClient.get("/fields/").then((r) => r.data),
  createField: (data: Record<string, unknown>) => apiClient.post("/fields/", data).then((r) => r.data),
  listCrops: () => apiClient.get("/crops/").then((r) => r.data),
  listCropCycles: () => apiClient.get("/crop-cycles/").then((r) => r.data),
  createCropCycle: (data: Record<string, unknown>) => apiClient.post("/crop-cycles/", data).then((r) => r.data),
  updateCropCycle: (id: string, data: Record<string, unknown>) =>
    apiClient.patch(`/crop-cycles/${id}/`, data).then((r) => r.data),
  listSoilRecords: () => apiClient.get("/soil-records/").then((r) => r.data),
  createSoilRecord: (data: Record<string, unknown>) => apiClient.post("/soil-records/", data).then((r) => r.data),
  listIrrigationRecords: () => apiClient.get("/irrigation-records/").then((r) => r.data),
  createIrrigationRecord: (data: Record<string, unknown>) =>
    apiClient.post("/irrigation-records/", data).then((r) => r.data),
  listInspections: () => apiClient.get("/field-inspections/").then((r) => r.data),
  createInspection: (data: Record<string, unknown>) =>
    apiClient.post("/field-inspections/", data).then((r) => r.data),
};

export const diseaseApi = {
  analyze: (formData: FormData) =>
    apiClient
      .post("/disease-detection/analyze/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data),
  history: (params?: Record<string, string>) =>
    apiClient.get("/disease-detection/history/", { params }).then((r) => r.data),
  modelStatus: () => apiClient.get("/disease-detection/model-status/").then((r) => r.data),
  expertReview: (id: string, data: Record<string, unknown>) =>
    apiClient.post(`/disease-detection/${id}/expert-review/`, data).then((r) => r.data),
  downloadReportPdf: (id: string) =>
    apiClient.get(`/disease-detection/${id}/report/`, { responseType: "blob" }).then((r) => r.data),
};

export const recommendationsApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get("/recommendations/", { params }).then((r) => r.data),
  approve: (id: string, notes: string) =>
    apiClient.post(`/recommendations/${id}/approve/`, { approval_notes: notes }).then((r) => r.data),
  reject: (id: string, notes: string) =>
    apiClient.post(`/recommendations/${id}/reject/`, { approval_notes: notes }).then((r) => r.data),
  knowledgeBase: (search?: string) =>
    apiClient.get("/disease-knowledge/", { params: search ? { search } : {} }).then((r) => r.data),
};

export const weatherApi = {
  current: (location: string, crop?: string) =>
    apiClient.get("/weather/current/", { params: { location, crop } }).then((r) => r.data),
  forecast: (location: string, days = 5) =>
    apiClient.get("/weather/forecast/", { params: { location, days } }).then((r) => r.data),
  alerts: (location: string, crop?: string) =>
    apiClient.get("/weather/alerts/", { params: { location, crop } }).then((r) => r.data),
};

export const yieldApi = {
  predict: (data: Record<string, unknown>) =>
    apiClient.post("/yield-prediction/predict/", data).then((r) => r.data),
  history: () => apiClient.get("/yield-prediction/history/").then((r) => r.data),
};

export const notificationsApi = {
  list: () => apiClient.get("/notifications/").then((r) => r.data),
  markRead: (id: string) => apiClient.post(`/notifications/${id}/read/`).then((r) => r.data),
  markAllRead: () => apiClient.post("/notifications/mark-all-read/").then((r) => r.data),
  getPreferences: () => apiClient.get("/notifications/preferences/").then((r) => r.data),
  updatePreferences: (data: Record<string, boolean>) =>
    apiClient.patch("/notifications/preferences/", data).then((r) => r.data),
};

export const reportsApi = {
  overview: () => apiClient.get("/reports/").then((r) => r.data),
  disease: (params?: Record<string, string>) =>
    apiClient.get("/reports/disease/", { params }).then((r) => r.data),
  yield: (params?: Record<string, string>) =>
    apiClient.get("/reports/yield/", { params }).then((r) => r.data),
  exportFile: (type: string, format: "csv" | "pdf", params?: Record<string, string>) =>
    apiClient
      .get("/reports/export/", { params: { type, export_format: format, ...params }, responseType: "blob" })
      .then((r) => r.data),
};

export const knowledgeApi = {
  articles: (params?: Record<string, string>) =>
    apiClient.get("/knowledge/articles/", { params }).then((r) => r.data),
  createArticle: (data: Record<string, unknown>) =>
    apiClient.post("/knowledge/articles/", data).then((r) => r.data),
  faqs: () => apiClient.get("/knowledge/faqs/").then((r) => r.data),
};

export const adminApi = {
  users: (search?: string) => apiClient.get("/users/", { params: search ? { search } : {} }).then((r) => r.data),
  activateUser: (id: string) => apiClient.post(`/users/${id}/activate/`).then((r) => r.data),
  deactivateUser: (id: string) => apiClient.post(`/users/${id}/deactivate/`).then((r) => r.data),
  roles: () => apiClient.get("/roles/").then((r) => r.data),
  permissions: () => apiClient.get("/permissions/").then((r) => r.data),
  assignRole: (userId: string, role_code: string, is_active = true) =>
    apiClient.post(`/users/${userId}/assign-role/`, { role_code, is_active }).then((r) => r.data),
  auditLogs: (params?: Record<string, string>) =>
    apiClient.get("/audit-logs/", { params }).then((r) => r.data),
};
