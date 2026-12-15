from django.urls import path

from .views import (
    ModelCatalogView,
    ModelConfigDiscoverView,
    ModelConfigProbeImageView,
    ModelConfigViewSet,
    ModelCredentialOptionsView,
    ModelSourceViewSet,
)

app_name = "model_config"

urlpatterns = [
    path(
        "",
        ModelConfigViewSet.as_view({"get": "list", "post": "create"}),
        name="list",
    ),
    path("discover/", ModelConfigDiscoverView.as_view(), name="discover"),
    path(
        "sources/",
        ModelSourceViewSet.as_view({"get": "list", "post": "create"}),
        name="sources",
    ),
    path(
        "sources/<int:pk>/",
        ModelSourceViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        ),
        name="source_detail",
    ),
    path("credentials/", ModelCredentialOptionsView.as_view(), name="credentials"),
    path("catalog/", ModelCatalogView.as_view(), name="catalog"),
    path(
        "<int:pk>/probe-image/",
        ModelConfigProbeImageView.as_view(),
        name="probe_image",
    ),
    path(
        "<int:pk>/",
        ModelConfigViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        ),
        name="detail",
    ),
]
