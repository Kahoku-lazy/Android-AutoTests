from __future__ import annotations

from django.db import IntegrityError, transaction
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import status, viewsets
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.shared.users import is_operator

from . import api
from .models import AIModelConfig
from .serializers import (
    ModelConfigSerializer,
    ModelDiscoverSerializer,
    ModelQuickCreateSerializer,
    ModelQuickUpdateSerializer,
    ModelSourceSerializer,
)
from .services import credentials


def _user_id(request) -> str:
    uid = getattr(request, "user_id", None)
    if uid is not None:
        return str(uid)
    user = getattr(request, "user", None)
    if user is not None and hasattr(user, "id"):
        return str(user.id)
    return ""


class ModelConfigViewSet(viewsets.ViewSet):
    queryset = AIModelConfig.objects.all()
    serializer_class = ModelConfigSerializer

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

    @extend_schema(exclude=True)
    def removed_collection(self, request, *args, **kwargs):
        raise NotFound("该接口已移除")

    @extend_schema(exclude=True)
    def removed_detail(self, request, *args, **kwargs):
        raise NotFound("该接口已移除")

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
            found = api.discover_models_for_kind(
                data["credential_type"],
                data.get("base_url", ""),
                data.get("api_key", ""),
                data["model_kind"],
            )
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(found)


class ModelQuickCreateView(APIView):
    @extend_schema(request=ModelQuickCreateSerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        serializer = ModelQuickCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                source, configs = api.quick_create_model_configs(serializer.validated_data)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        except IntegrityError as exc:
            raise ValidationError("模型创建冲突，请检查是否重复") from exc
        return Response(
            {
                "source": ModelSourceSerializer(source).data,
                "configs": ModelConfigSerializer(configs, many=True).data,
            },
            status=status.HTTP_201_CREATED,
        )


class ModelQuickUpdateView(APIView):
    @extend_schema(request=ModelQuickUpdateSerializer, responses=OpenApiTypes.OBJECT)
    def patch(self, request, pk: int):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        serializer = ModelQuickUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                config = api.quick_update_model_config(pk, serializer.validated_data)
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        except IntegrityError as exc:
            raise ValidationError("该密钥下已有同名模型") from exc
        return Response(ModelConfigSerializer(config).data)


class ModelCredentialOptionsView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        return Response({"credentials": credentials.credential_options()})


class ModelCatalogView(APIView):
    @extend_schema(
        parameters=[
            OpenApiParameter("credential_type", OpenApiTypes.STR, required=True),
            OpenApiParameter("model_kind", OpenApiTypes.STR, required=False),
            OpenApiParameter("model_class", OpenApiTypes.STR, required=False),
        ],
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        model_kind = str(request.query_params.get("model_kind") or "chat").strip()
        credential_type = str(request.query_params.get("credential_type") or "").strip()
        model_class = str(request.query_params.get("model_class") or "").strip()
        if not credential_type:
            raise ValidationError("缺少 API 协议")
        try:
            if model_kind not in credentials.SUPPORTED_MODEL_KINDS:
                raise ValueError(f"不支持的模型类型 {model_kind!r}")
            if model_kind not in credentials.credential_kinds(credential_type):
                raise ValueError(f"该凭证不支持 {model_kind} 模型")
            data = credentials.model_catalog(credential_type, model_kind, model_class)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(data)
