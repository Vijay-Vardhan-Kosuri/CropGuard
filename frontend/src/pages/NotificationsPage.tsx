import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, CheckCheck } from "lucide-react";
import { notificationsApi } from "../api/services";
import { useToast } from "../context/ToastContext";
import type { NotificationItem } from "../types";

export function NotificationsPage() {
  const { showToast } = useToast();
  const qc = useQueryClient();

  const { data: listData, isLoading } = useQuery({
    queryKey: ["notifications"],
    queryFn: notificationsApi.list,
  });
  const { data: prefs } = useQuery({
    queryKey: ["notification-prefs"],
    queryFn: notificationsApi.getPreferences,
  });

  const notifications: NotificationItem[] = listData?.results || listData || [];

  const markReadMut = useMutation({
    mutationFn: notificationsApi.markRead,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const markAllMut = useMutation({
    mutationFn: notificationsApi.markAllRead,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["notifications"] });
      showToast("All notifications marked as read.");
    },
  });

  const prefMut = useMutation({
    mutationFn: notificationsApi.updatePreferences,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["notification-prefs"] });
      showToast("Notification preferences saved.");
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Notifications & Alerts</h1>
          <p className="text-sm text-[#5A6658]">Disease, weather, expert review, and yield prediction alerts.</p>
        </div>
        <button onClick={() => markAllMut.mutate()} className="btn-secondary">
          <CheckCheck className="w-4 h-4" /> Mark All Read
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 card p-5 space-y-3">
          <h2 className="text-base font-semibold flex items-center gap-2">
            <Bell className="w-4 h-4 text-[#2F6B3B]" /> Alert Feed
          </h2>
          {isLoading ? (
            <p className="text-sm text-[#5A6658]">Loading notifications...</p>
          ) : notifications.length === 0 ? (
            <p className="text-sm text-[#5A6658]">No notifications yet.</p>
          ) : (
            <div className="divide-y divide-[#E3DFD3]">
              {notifications.map((n) => (
                <div key={n.id} className={`py-3 flex items-start justify-between gap-3 ${n.is_read ? "opacity-70" : ""}`}>
                  <div>
                    <div className="text-sm font-medium">{n.title}</div>
                    <p className="text-xs text-[#5A6658] mt-0.5">{n.message}</p>
                    <div className="text-[11px] text-[#7B8778] mt-1">{new Date(n.created_at).toLocaleString()}</div>
                  </div>
                  {!n.is_read && (
                    <button onClick={() => markReadMut.mutate(n.id)} className="btn-secondary py-1 px-2.5 text-xs shrink-0">
                      Mark Read
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card p-5 space-y-3 h-fit">
          <h2 className="text-base font-semibold">Notification Preferences</h2>
          {prefs &&
            [
              ["disease_alerts", "Disease Detection Alerts"],
              ["weather_alerts", "Weather & Frost Alerts"],
              ["crop_reminders", "Crop & Harvest Reminders"],
              ["expert_reviews", "Expert Review Updates"],
              ["yield_alerts", "Yield Prediction Alerts"],
              ["security_alerts", "Account Security Alerts"],
            ].map(([key, label]) => (
              <label key={key} className="flex items-center justify-between text-sm py-1.5 border-b border-[#E3DFD3]">
                <span>{label}</span>
                <input
                  type="checkbox"
                  checked={Boolean(prefs[key])}
                  onChange={(e) => prefMut.mutate({ [key]: e.target.checked })}
                />
              </label>
            ))}
        </div>
      </div>
    </div>
  );
}
