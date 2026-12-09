from __future__ import annotations

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.shared.users import is_superuser

from . import api, retrieval
from .serializers import (
    KnowledgeModuleSerializer,
    ModulePatchSerializer,
    ModuleWriteSerializer,
    QuerySerializer,
    RetrievalSettingsSerializer,
)


def _user_id(request) -> str:
    return str(getattr(request, "user_id", "") or "")


def _require_superuser(request) -> None:
    if not is_superuser(_user_id(request)):
        raise PermissionDenied("Forbidden")


def _module_or_404(pk: int):
    module = api.get_module(int(pk))
    if module is None:
        raise NotFound("模块不存在")
    return module


class RetrievalSettingsAPIView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        _require_superuser(request)
        row = api.get_retrieval_settings()
        if row is None:
            return Response({"configured": False})
        return Response(
            {
                "configured": True,
                **RetrievalSettingsSerializer(row).data,
                "reindex_required": False,
            }
        )

    @extend_schema(request=RetrievalSettingsSerializer, responses=OpenApiTypes.OBJECT)
    def put(self, request):
        _require_superuser(request)
        serializer = RetrievalSettingsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            row, invalidated = api.save_retrieval_settings(**serializer.validated_data)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(
            {
                "configured": True,
                **RetrievalSettingsSerializer(row).data,
                "reindex_required": invalidated,
            }
        )


class KnowledgeModuleListAPIView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        modules = KnowledgeModuleSerializer(api.list_modules(), many=True).data
        return Response({"modules": modules})

    @extend_schema(request=ModuleWriteSerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        _require_superuser(request)
        serializer = ModuleWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            module = api.create_module(**serializer.validated_data)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(KnowledgeModuleSerializer(module).data, status=201)


class KnowledgeModuleDetailAPIView(APIView):
    @extend_schema(request=ModulePatchSerializer, responses=OpenApiTypes.OBJECT)
    def patch(self, request, pk: int):
        _require_superuser(request)
        _module_or_404(pk)
        serializer = ModulePatchSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        if not serializer.validated_data:
            raise ValidationError("至少提供一个要修改的字段")
        try:
            module = api.update_module(int(pk), **serializer.validated_data)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(KnowledgeModuleSerializer(module).data)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, pk: int):
        _require_superuser(request)
        _module_or_404(pk)
        api.delete_module(int(pk))
        return Response({"deleted": True})


class KnowledgeModuleIndexAPIView(APIView):
    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def post(self, request, pk: int):
        _require_superuser(request)
        module = _module_or_404(pk)
        outcome = retrieval.index_module(name=module.name)
        return Response(
            {
                "ok": outcome["status"],
                "error": outcome["error"],
                "reindexed": outcome["reindexed"],
            }
        )


class KnowledgeQueryAPIView(APIView):
    @extend_schema(request=QuerySerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        serializer = QuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = retrieval.search(
            question=data["question"],
            bases=data["bases"],
            top_k=data.get("top_k"),
        )
        return Response(result)
