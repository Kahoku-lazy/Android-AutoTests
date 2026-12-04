from django.urls import path
from rest_framework.routers import DefaultRouter

from .views_drf import (
    AgentReportView,
    AssistantAttachmentThumbView,
    AssistantAvatarView,
    AssistantPublishView,
    AssistantSessionView,
    AssistantThreadAttachmentDeleteView,
    AssistantThreadAttachmentView,
    AssistantThreadDeleteView,
    AssistantThreadDetailView,
    AssistantThreadLogFileView,
    AssistantThreadLogView,
    AssistantThreadStreamView,
    AssistantViewSet,
    EvalCandidateView,
    EvalCaseDetailView,
    EvalCaseView,
    EvalMethodView,
    EvalReportView,
    EvalScoreView,
    EvalSuiteScoreView,
    ModelOptionsView,
    SkillCatalogView,
    SopWorkflowDetailView,
    SopWorkflowView,
    ToolCatalogView,
    WorkflowPublishView,
)

app_name = "ai"

router = DefaultRouter()
router.register("assistants", AssistantViewSet, basename="ai_assistant_card")

urlpatterns = [
    path("model-options/", ModelOptionsView.as_view(), name="ai_model_options"),
    path("tool-catalog/", ToolCatalogView.as_view(), name="ai_tool_catalog"),
    path("skill-catalog/", SkillCatalogView.as_view(), name="ai_skill_catalog"),
    path("eval-methods/", EvalMethodView.as_view(), name="ai_eval_methods"),
    path("eval-cases/", EvalCaseView.as_view(), name="ai_eval_cases"),
    path("eval-cases/<int:case_id>/", EvalCaseDetailView.as_view(), name="ai_eval_case_detail"),
    path("eval-reports/<int:run_id>/", EvalReportView.as_view(), name="ai_eval_report"),
    path("eval-runs/", EvalSuiteScoreView.as_view(), name="ai_eval_runs"),
    path("eval-scores/", EvalScoreView.as_view(), name="ai_eval_scores"),
    path("eval-candidates/", EvalCandidateView.as_view(), name="ai_eval_candidates"),
    path("eval-suite-scores/", EvalSuiteScoreView.as_view(), name="ai_eval_suite_scores"),
    path("agent-reports/<str:run>/<str:name>/", AgentReportView.as_view(), name="ai_agent_report"),
    path("sop-workflows/", SopWorkflowView.as_view(), name="ai_sop_workflows"),
    path(
        "sop-workflows/<int:workflow_id>/publish/",
        WorkflowPublishView.as_view(),
        name="ai_sop_workflow_publish",
    ),
    path(
        "sop-workflows/<int:workflow_id>/",
        SopWorkflowDetailView.as_view(),
        name="ai_sop_workflow_detail",
    ),
    path(
        "assistants/sessions/",
        AssistantSessionView.as_view(),
        name="ai_assistant_sessions",
    ),
    path(
        "assistants/threads/<str:thread_id>/attachments/",
        AssistantThreadAttachmentView.as_view(),
        name="ai_assistant_thread_attachments",
    ),
    path(
        "assistants/threads/<str:thread_id>/attachments/<int:attachment_id>/thumb/",
        AssistantAttachmentThumbView.as_view(),
        name="ai_assistant_thread_attachment_thumb",
    ),
    path(
        "assistants/threads/<str:thread_id>/attachments/<int:attachment_id>/",
        AssistantThreadAttachmentDeleteView.as_view(),
        name="ai_assistant_thread_attachment_detail",
    ),
    path(
        "assistants/threads/<str:thread_id>/logs/",
        AssistantThreadLogView.as_view(),
        name="ai_assistant_thread_logs",
    ),
    path(
        "assistants/threads/<str:thread_id>/logs/<str:report_id>/",
        AssistantThreadLogFileView.as_view(),
        name="ai_assistant_thread_log_file",
    ),
    path(
        "assistants/threads/<str:thread_id>/stream/",
        AssistantThreadStreamView.as_view(),
        name="ai_assistant_thread_stream",
    ),
    path(
        "assistants/threads/<str:thread_id>/",
        AssistantThreadDetailView.as_view(),
        name="ai_assistant_thread_detail",
    ),
    path(
        "assistants/threads/<str:thread_id>/delete/",
        AssistantThreadDeleteView.as_view(),
        name="ai_assistant_thread_delete",
    ),
    path(
        "assistants/<str:assistant_id>/publish/",
        AssistantPublishView.as_view(),
        name="ai_assistant_publish",
    ),
    path(
        "assistants/<str:assistant_id>/avatar/",
        AssistantAvatarView.as_view(),
        name="ai_assistant_avatar",
    ),
    *router.urls,
]
