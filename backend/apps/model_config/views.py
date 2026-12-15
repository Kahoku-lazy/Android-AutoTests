from __future__ import annotations

import base64
import io
import os

import httpx

from django.db import IntegrityError, transaction
from drf_spectacular.utils import OpenApiTypes, extend_schema
from PIL import Image
from rest_framework import status, viewsets
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.shared.users import is_operator

from . import api
from .models import AIModelConfig, AIModelSource
from .serializers import (
    ModelConfigSerializer,
    ModelDiscoverSerializer,
    ModelSourceSerializer,
)
from .services import catalog, credentials

PROBE_TIMEOUT_SECONDS = 20


def _probe_png_data_url() -> str:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), (220, 30, 30)).save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _user_id(request) -> str:
    uid = getattr(request, "user_id", None)
    if uid is not None:
        return str(uid)
    user = getattr(request, "user", None)
    if user is not None and hasattr(user, "id"):
        return str(user.id)
    return ""


class ModelConfigViewSet(viewsets.ModelViewSet):
    queryset = AIModelConfig.objects.all()
    serializer_class = ModelConfigSerializer
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def list(self, request, *args, **kwargs):
        self._require_operator(request)
        kind = request.query_params.get("model_kind", "")
        configs = api.list_model_configs(kind)
        return Response({"configs": ModelConfigSerializer(configs, many=True).data})

    def retrieve(self, request, *args, **kwargs):
        self._require_operator(request)
        try:
            config = api.get_model_config(self.kwargs["pk"])
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        return Response(ModelConfigSerializer(config).data)

    def create(self, request, *args, **kwargs):
        self._require_operator(request)
        serializer = ModelConfigSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                config = api.create_model_config(serializer.validated_data)
        except IntegrityError as exc:
            raise ValidationError("该密钥下已有同名模型") from exc
        return Response(ModelConfigSerializer(config).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        self._require_operator(request)
        try:
            existing = api.get_model_config(self.kwargs["pk"])
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        serializer = ModelConfigSerializer(
            data=request.data, partial=True, context={"existing": existing}
        )
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                config = api.update_model_config(self.kwargs["pk"], serializer.validated_data)
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except IntegrityError as exc:
            raise ValidationError("该密钥下已有同名模型") from exc
        return Response(ModelConfigSerializer(config).data)

    def destroy(self, request, *args, **kwargs):
        self._require_operator(request)
        try:
            api.delete_model_config(self.kwargs["pk"])
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({})

    def _require_operator(self, request) -> None:
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")


class ModelConfigDiscoverView(APIView):
    @extend_schema(request=ModelDiscoverSerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        serializer = ModelDiscoverSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            found = api.discover_model_names(data["source"])
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(found)


class ModelSourceListView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        sources = api.list_model_sources()
        return Response({"sources": ModelSourceSerializer(sources, many=True).data})


class ModelSourceViewSet(viewsets.ModelViewSet):
    queryset = AIModelSource.objects.none()
    serializer_class = ModelSourceSerializer
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def list(self, request, *args, **kwargs):
        self._require_operator(request)
        sources = api.list_model_sources()
        return Response({"sources": ModelSourceSerializer(sources, many=True).data})

    def retrieve(self, request, *args, **kwargs):
        self._require_operator(request)
        try:
            source = api.get_model_source(self.kwargs["pk"])
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        return Response(ModelSourceSerializer(source).data)

    def create(self, request, *args, **kwargs):
        self._require_operator(request)
        serializer = ModelSourceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                source = api.create_model_source(serializer.validated_data)
        except IntegrityError as exc:
            raise ValidationError("该来源名称已存在") from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(ModelSourceSerializer(source).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        self._require_operator(request)
        try:
            existing = api.get_model_source(self.kwargs["pk"])
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        serializer = ModelSourceSerializer(
            data=request.data, partial=True, context={"existing": existing}
        )
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                source = api.update_model_source(self.kwargs["pk"], serializer.validated_data)
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except IntegrityError as exc:
            raise ValidationError("该来源名称已存在") from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(ModelSourceSerializer(source).data)

    def destroy(self, request, *args, **kwargs):
        self._require_operator(request)
        try:
            api.delete_model_source(self.kwargs["pk"])
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({})

    def _require_operator(self, request) -> None:
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")


class ModelCredentialOptionsView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        return Response({"credentials": credentials.credential_options()})


class ModelCatalogView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        source_name = str(request.query_params.get("source") or "").strip()
        model_kind = str(request.query_params.get("model_kind") or "chat").strip()
        if not source_name:
            raise ValidationError("缺少来源")
        try:
            source = catalog.get_model_source(source_name)
            data = credentials.model_catalog(source.credential_type, model_kind)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(data)


class ModelConfigProbeImageView(APIView):
    @extend_schema(request=None, responses=OpenApiTypes.OBJECT)
    def post(self, request, pk: int):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        try:
            config = api.get_model_config(pk)
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        if config.model_kind != "chat":
            raise ValidationError("只有聊天模型支持图片探测")
        base = (config.base_url or "").rstrip("/")
        if not base:
            raise ValidationError("该模型没有配置 API 地址")
        api_key = os.environ.get(config.api_key_env, "")
        if not api_key:
            raise ValidationError(f"没有配置密钥 {config.api_key_env}")
        body = {
            "model": config.model_name,
            "max_tokens": 16,
            "stream": False,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "这张图是什么颜色？只回一个颜色词。"},
                        {"type": "image_url", "image_url": {"url": _probe_png_data_url()}},
                    ],
                }
            ],
        }
        try:
            response = httpx.post(
                f"{base}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json=body,
                timeout=PROBE_TIMEOUT_SECONDS,
            )
        except Exception as exc:  # noqa: BLE001 - 网络异常统一转 400
            raise ValidationError(f"探测请求失败：{exc}") from exc
        if response.status_code != 200:
            detail = (response.text or "")[:160]
            raise ValidationError(f"端点拒绝了图片请求：HTTP {response.status_code} {detail}")
        types = list(dict.fromkeys([*(config.input_types or []), "image/png"]))
        api.update_model_config(pk, {"input_types": types})
        return Response({"input_types": types})
