from django.urls import path

from backend.apps.bug_manager.views import (
    BugBatchStatusAPIView,
    BugClearAPIView,
    BugDetailAPIView,
    BugListAPIView,
    BugSyncAPIView,
)

app_name = "bugs"

urlpatterns = [
    path("", BugListAPIView.as_view(), name="bug_list"),
    path("sync/", BugSyncAPIView.as_view(), name="bug_sync"),
    path("clear/", BugClearAPIView.as_view(), name="bug_clear"),
    path("batch-status/", BugBatchStatusAPIView.as_view(), name="bug_batch_status"),
    path("<int:bug_id>/", BugDetailAPIView.as_view(), name="bug_detail"),
]
