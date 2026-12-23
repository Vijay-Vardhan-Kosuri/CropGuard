from django.urls import path

from .views import (
    MarkAllNotificationsReadView,
    MarkNotificationReadView,
    NotificationListView,
    NotificationPreferenceView,
)

urlpatterns = [
    path("notifications/", NotificationListView.as_view(), name="notifications-list"),
    path(
        "notifications/mark-all-read/",
        MarkAllNotificationsReadView.as_view(),
        name="notifications-mark-all",
    ),
    path(
        "notifications/<uuid:pk>/read/",
        MarkNotificationReadView.as_view(),
        name="notifications-mark-read",
    ),
    path(
        "notifications/preferences/",
        NotificationPreferenceView.as_view(),
        name="notifications-preferences",
    ),
]
