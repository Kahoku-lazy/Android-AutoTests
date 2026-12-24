from django.urls import path

from .views import (
    ModelCatalogView,
    ModelConfigDiscoverView,
    ModelConfigViewSet,
    ModelCredentialOptionsView,
    ModelQuickCreateView,
    ModelQuickUpdateView,
)

app_name = "model_config"

urlpatterns = [
    path(
        "",
        ModelConfigViewSet.as_view({"get": "list", "post": "removed_collection"}),
        name="list",
    ),
    path("discover/", ModelConfigDiscoverView.as_view(), name="discover"),
    path("quick-create/", ModelQuickCreateView.as_view(), name="quick_create"),
    path(
        "<int:pk>/quick-update/",
        ModelQuickUpdateView.as_view(),
        name="quick_update",
    ),
    path("credentials/", ModelCredentialOptionsView.as_view(), name="credentials"),
    path("catalog/", ModelCatalogView.as_view(), name="catalog"),
    path(
        "<int:pk>/",
        ModelConfigViewSet.as_view(
            {"get": "retrieve", "patch": "removed_detail", "delete": "destroy"}
        ),
        name="detail",
    ),
]
