from django.urls import path

from .views import ReportDocumentView, ReportLegacyView, ReportListAPIView, ReportMediaView

app_name = "reports"

urlpatterns = [
    path("", ReportListAPIView.as_view(), name="list"),
    path("<str:run>/<str:name>/document/", ReportDocumentView.as_view(), name="document"),
    path("<str:run>/<str:name>/file/", ReportLegacyView.as_view(), name="legacy"),
    path("<str:run>/<str:name>/media/<str:key>/", ReportMediaView.as_view(), name="media"),
]
