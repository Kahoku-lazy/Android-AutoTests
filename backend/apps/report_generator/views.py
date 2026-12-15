from django.http import FileResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.apps.report_generator.report_documents import (
    document_part,
    legacy_file,
    media_file,
    report_row,
    visible_report,
)
from backend.apps.report_generator.report_inventory import build_report_inventory

REPORT_TAG = "reports"

DOCUMENT_PARAMETERS = [
    OpenApiParameter(
        "part",
        OpenApiTypes.STR,
        OpenApiParameter.QUERY,
        description="分段：meta / report / trace / events / raw（默认 meta）",
    ),
    OpenApiParameter("cursor", OpenApiTypes.STR, OpenApiParameter.QUERY, description="事件游标"),
    OpenApiParameter("limit", OpenApiTypes.STR, OpenApiParameter.QUERY, description="事件单页条数"),
]

LIST_PARAMETERS = [
    OpenApiParameter(
        "source", OpenApiTypes.STR, OpenApiParameter.QUERY, description="来源过滤：sop / agent"
    ),
    OpenApiParameter(
        "keyword",
        OpenApiTypes.STR,
        OpenApiParameter.QUERY,
        description="关键字：用例名称 / 任务 ID / 助手名称 / 助手编号",
    ),
    OpenApiParameter(
        "start_date", OpenApiTypes.DATE, OpenApiParameter.QUERY, description="起始日期"
    ),
    OpenApiParameter("end_date", OpenApiTypes.DATE, OpenApiParameter.QUERY, description="结束日期"),
]


class ReportListAPIView(APIView):
    @extend_schema(
        tags=[REPORT_TAG],
        operation_id="report_list",
        parameters=LIST_PARAMETERS,
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request):
        query = request.query_params
        return Response(
            build_report_inventory(
                getattr(request, "user_id", None),
                source=(query.get("source") or "").strip(),
                keyword=(query.get("keyword") or "").strip(),
                start_date=(query.get("start_date") or "").strip(),
                end_date=(query.get("end_date") or "").strip(),
            )
        )


class ReportDocumentView(APIView):
    @extend_schema(
        tags=[REPORT_TAG],
        operation_id="report_document",
        parameters=DOCUMENT_PARAMETERS,
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request, run: str, name: str):
        row = report_row(getattr(request, "user_id", None), run, name)
        if row is None:
            return Response({"message": "报告不存在"}, status=status.HTTP_404_NOT_FOUND)
        query = request.query_params
        try:
            payload = document_part(
                run,
                name,
                (query.get("part") or "meta").strip() or "meta",
                cursor=(query.get("cursor") or "").strip(),
                limit=(query.get("limit") or "").strip(),
                row=row,
            )
        except ValueError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        if payload is None:
            return Response({"message": "报告不存在"}, status=status.HTTP_404_NOT_FOUND)
        return Response(payload)


class ReportLegacyView(APIView):
    @extend_schema(
        tags=[REPORT_TAG],
        operation_id="report_legacy",
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request, run: str, name: str):
        if report_row(getattr(request, "user_id", None), run, name) is None:
            return Response({"message": "报告不存在"}, status=status.HTTP_404_NOT_FOUND)
        path = legacy_file(run, name)
        if path is None:
            return Response({"message": "报告不存在"}, status=status.HTTP_404_NOT_FOUND)
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return Response({"message": "报告不存在"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"run": run, "name": name, "content": content})


class ReportMediaView(APIView):
    @extend_schema(
        tags=[REPORT_TAG],
        operation_id="report_media",
        responses={(200, "image/png"): OpenApiTypes.BINARY},
    )
    def get(self, request, run: str, name: str, key: str):
        if not visible_report(getattr(request, "user_id", None), run, name):
            return Response({"message": "报告不存在"}, status=status.HTTP_404_NOT_FOUND)
        found = media_file(run, name, key)
        if found is None:
            return Response({"message": "媒体不存在"}, status=status.HTTP_404_NOT_FOUND)
        path, media_type = found
        response = FileResponse(path.open("rb"), content_type=media_type)
        response["Cache-Control"] = "private, max-age=86400"
        return response
