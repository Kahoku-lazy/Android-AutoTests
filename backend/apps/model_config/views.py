from django.db import IntegrityError, transaction
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import status, viewsets
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.shared.users import is_operator

from . import api
from .models import AIModelConfig
from .serializers import ModelConfigSerializer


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
        serializer = ModelConfigSerializer(data=request.data, partial=True)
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
    @extend_schema(request=ModelConfigSerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        if not is_operator(_user_id(request)):
            raise PermissionDenied("Forbidden")
        serializer = ModelConfigSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            found = api.discover_model_names(
                data["provider"], data["api_key_env"], data.get("base_url") or ""
            )
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response(found)
