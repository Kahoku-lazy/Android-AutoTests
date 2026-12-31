from django.urls import path

from .views import (
    ApiCredentialCreateView,
    ApiCredentialDiscoverView,
    ApiCredentialMergedListView,
    ApiCredentialModelClassificationView,
)

app_name = "model_config"

urlpatterns = [
    path(
        "api-credentials/discover/",
        ApiCredentialDiscoverView.as_view(),
        name="api_credential_discover",
    ),
    path(
        "api-credentials/",
        ApiCredentialCreateView.as_view(),
        name="api_credential_create",
    ),
    path(
        "api-credentials/merged/",
        ApiCredentialMergedListView.as_view(),
        name="api_credential_merged",
    ),
    path(
        "api-credentials/models/<int:pk>/",
        ApiCredentialModelClassificationView.as_view(),
        name="api_credential_model_classification",
    ),
]
