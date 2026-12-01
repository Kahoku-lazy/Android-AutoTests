from django.urls import path

from .views import ModelConfigDiscoverView, ModelConfigViewSet

app_name = "model_config"

urlpatterns = [
    path(
        "",
        ModelConfigViewSet.as_view({"get": "list", "post": "create"}),
        name="list",
    ),
    path("discover/", ModelConfigDiscoverView.as_view(), name="discover"),
    path(
        "<int:pk>/",
        ModelConfigViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        ),
        name="detail",
    ),
]
