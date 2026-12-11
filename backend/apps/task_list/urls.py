from django.urls import path

from .media_views import TaskMediaLinkAPIView
from .views import (
    AgentTaskBulkDeleteAPIView,
    AgentTaskCancelAPIView,
    AgentTaskClearAPIView,
    AgentTaskDeleteAPIView,
    AgentTaskDetailAPIView,
    AgentTaskListAPIView,
    AgentTaskRerunAPIView,
    AgentTaskStatsAPIView,
    TaskMediaAPIView,
    TaskSubmitAPIView,
    WorkflowOptionsAPIView,
)
from .views_upload import UploadFileAPIView

app_name = "tasks"

urlpatterns = [
    path("submit/", TaskSubmitAPIView.as_view(), name="task_submit"),
    path("workflow-options/", WorkflowOptionsAPIView.as_view(), name="task_workflow_options"),
    path("upload-file/", UploadFileAPIView.as_view(), name="task_upload_file"),
    path("", AgentTaskListAPIView.as_view(), name="task_list"),
    path("stats/", AgentTaskStatsAPIView.as_view(), name="task_stats"),
    path("clear/", AgentTaskClearAPIView.as_view(), name="task_clear"),
    path("delete/", AgentTaskBulkDeleteAPIView.as_view(), name="task_delete_bulk"),
    path("<int:task_id>/media/<int:media_id>/", TaskMediaAPIView.as_view(), name="task_media"),
    path(
        "<int:task_id>/media/<int:media_id>/link/",
        TaskMediaLinkAPIView.as_view(),
        name="task_media_link",
    ),
    path("<int:task_id>/", AgentTaskDetailAPIView.as_view(), name="task_detail"),
    path("<int:task_id>/delete/", AgentTaskDeleteAPIView.as_view(), name="task_delete"),
    path("<int:task_id>/rerun/", AgentTaskRerunAPIView.as_view(), name="task_rerun"),
    path("<int:task_id>/cancel/", AgentTaskCancelAPIView.as_view(), name="task_cancel"),
]
