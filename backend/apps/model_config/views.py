from __future__ import annotations

import logging

from django.db import IntegrityError, transaction
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.shared.users import is_operator

from . import api
from .serializers import (
    ApiCredentialCreateSerializer,
    ApiCredentialDiscoverSerializer,
    ApiCredentialModelClassificationSerializer,
)

logger = logging.getLogger(__name__)


def _user_id(request) -> str:
    uid = getattr(request, "user_id", None)
    if uid is not None:
        return str(uid)
    user = getattr(request, "user", None)
    if user is not None and hasattr(user, "id"):
        return str(user.id)
    return ""


class ApiCredentialDiscoverView(APIView):
    @extend_schema(
        request=ApiCredentialDiscoverSerializer,
        responses=OpenApiTypes.OBJECT,
    )
    def post(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        serializer = ApiCredentialDiscoverSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            models = api.discover_api_models(
                data["api_protocol"],
                data["base_url"],
                data.get("api_key", ""),
            )
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"count": len(models), "models": models})


class ApiCredentialCreateView(APIView):
    @extend_schema(
        request=ApiCredentialCreateSerializer,
        responses=OpenApiTypes.OBJECT,
    )
    def post(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        serializer = ApiCredentialCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                credential, rows = api.create_api_credential(serializer.validated_data)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        except IntegrityError as exc:
            message = str(exc)
            if "ai_model_credentials.name" in message:
                raise ValidationError("配置名称已存在") from exc
            logger.warning("保存 API 凭证模型信息失败: %s", exc)
            raise ValidationError("模型信息保存冲突，请重新加载模型后再保存") from exc
        payload = [
            {
                "id": row.id,
                "model_id": row.model_id,
                "display_name": row.display_name,
                "owned_by": row.owned_by,
                "model_kind": row.model_kind,
                "model_class": row.model_class,
                "dimensions": row.dimensions,
                "metadata": row.metadata,
                "fetched_at": row.fetched_at,
            }
            for row in rows
        ]
        return Response(
            {
                "credential": {
                    "id": credential.id,
                    "name": credential.name,
                    "api_protocol": credential.api_protocol,
                    "base_url": credential.base_url,
                    "api_key_hint": credential.api_key_hint,
                    "has_api_key": bool(credential.api_key_encrypted),
                    "last_fetched_at": credential.last_fetched_at,
                },
                "count": len(payload),
                "models": payload,
            },
            status=status.HTTP_201_CREATED,
        )


class ApiCredentialMergedListView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        kind = str(request.query_params.get("model_kind") or "").strip()
        rows = api.list_credential_models(kind)
        return Response({"count": len(rows), "rows": rows})


class ApiCredentialModelClassificationView(APIView):
    @extend_schema(
        request=ApiCredentialModelClassificationSerializer,
        responses=OpenApiTypes.OBJECT,
    )
    def patch(self, request, pk: int):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        serializer = ApiCredentialModelClassificationSerializer(
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        try:
            row = api.update_credential_model_classification(pk, serializer.validated_data)
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(
            {
                "id": row.id,
                "credential_id": row.credential_id,
                "model_id": row.model_id,
                "model_kind": row.model_kind,
                "model_class": row.model_class,
                "dimensions": row.dimensions,
                "updated_at": row.updated_at,
            }
        )

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, pk: int):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        try:
            result = api.delete_credential_model(pk)
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(result)
