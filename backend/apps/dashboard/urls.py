from django.urls import path

from .views import DashboardActivitiesAPIView, DashboardStatsAPIView

app_name = "dashboard"

urlpatterns = [
    path("dashboard/stats/", DashboardStatsAPIView.as_view(), name="dashboard_stats"),
    path(
        "dashboard/activities/", DashboardActivitiesAPIView.as_view(), name="dashboard_activities"
    ),
]
