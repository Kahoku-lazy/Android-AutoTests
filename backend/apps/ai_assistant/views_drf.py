import base64
import time

from django.core.signing import BadSignature, Signer
from django.http import HttpResponse
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import status, viewsets
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from backend.shared.users import is_assistant_author, is_operator

from . import api
from .models import AIAssistant
from .serializers import (
    AssistantInputSerializer,
    AssistantOutputSerializer,
    ModelOptionSerializer,
    SopWorkflowInputSerializer,
    SopWorkflowOutputSerializer,
)


def _user_id(request) -> str:
    uid = getattr(request, "user_id", None)
    if uid is not None:
        return str(uid)
    user = getattr(request, "user", None)
    if user is not None and hasattr(user, "id"):
        return str(user.id)
    return ""


def _visible_card(assistant_id: str, user_id: str):
    card = api.get_assistant(assistant_id)
    if card is None:
        raise NotFound("助手不存在")
    if is_assistant_author(user_id) or card.release_state == "published":
        return card
    raise NotFound("助手不存在")


def _visible_thread(thread_id: str, user_id: str):
    thread = api.get_thread(thread_id)
    if thread is None:
        return None
    if thread.assistant_id:
        _visible_card(thread.assistant_id, user_id)
    owner = str(thread.user_id or "")
    if owner:
        if owner != str(user_id):
            return None
    elif not is_assistant_author(user_id):
        return None
    return thread


class ModelOptionsView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        user_id = _user_id(request)
        if not (is_operator(user_id) or is_assistant_author(user_id)):
            raise PermissionDenied("Forbidden")
        configs = api.list_selectable_model_configs(user_id)
        return Response({"models": ModelOptionSerializer(configs, many=True).data})


class AssistantViewSet(viewsets.ModelViewSet):
    queryset = AIAssistant.objects.all()
    lookup_field = "assistant_id"
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_serializer_class(self):
        if self.action in ("create", "partial_update"):
            return AssistantInputSerializer
        return AssistantOutputSerializer

    def get_queryset(self):
        rows = api.list_assistants()
        if is_assistant_author(_user_id(self.request)):
            return rows
        return rows.filter(release_state="published")

    def list(self, request, *args, **kwargs):
        return Response(self.get_serializer(self.get_queryset(), many=True).data)

    def retrieve(self, request, *args, **kwargs):
        return Response(self.get_serializer(self.get_object()).data)

    def create(self, request, *args, **kwargs):
        self._require_author(request)
        payload = _assistant_payload(request)
        serializer = AssistantInputSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if (
            not data.get("display_name")
            or not data.get("model_config_id")
            or not data.get("agent_kind")
        ):
            raise ValidationError("名称、类型与模型配置不能为空")
        if not api.can_select_model(_user_id(request), data["model_config_id"]):
            raise PermissionDenied("不能使用该模型")
        try:
            card = api.create_assistant(
                data["display_name"],
                data["model_config_id"],
                data.get("system_prompt", ""),
                data["agent_kind"],
                avatar=_avatar_bytes(request),
                tools=data.get("tools") or [],
                skills=data.get("skills") or [],
            )
        except api.AssistantRoleMissingError as exc:
            raise ValidationError(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        except api.AvatarRejectedError as exc:
            raise ValidationError(str(exc)) from exc
        except api.AssistantIdExhaustedError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response(
            AssistantOutputSerializer(card).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(self, request, *args, **kwargs):
        self._require_author(request)
        serializer = AssistantInputSerializer(data=_assistant_payload(request), partial=True)
        serializer.is_valid(raise_exception=True)
        payload = dict(serializer.validated_data)
        if "model_config_id" in payload and not api.can_select_model(
            _user_id(request), payload["model_config_id"]
        ):
            raise PermissionDenied("不能使用该模型")
        if "avatar" in request.FILES or request.data.get("clear_avatar"):
            payload["avatar"] = _avatar_bytes(request)
        try:
            card = api.update_assistant(self.get_object(), payload)
        except api.AssistantRoleMissingError as exc:
            raise ValidationError(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        except api.AvatarRejectedError as exc:
            raise ValidationError(str(exc)) from exc
        except api.AssistantRevisionConflict as exc:
            return Response({"message": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response(AssistantOutputSerializer(card).data)

    def destroy(self, request, *args, **kwargs):
        self._require_author(request)
        card = self.get_object()
        assistant_id = card.assistant_id
        try:
            api.delete_assistant(card)
        except api.AssistantInUseError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"assistant_id": assistant_id})

    def _require_author(self, request) -> None:
        if not is_assistant_author(_user_id(request)):
            raise PermissionDenied("Forbidden")


class AssistantThreadLogView(APIView):
    def get_permissions(self):
        if self.kwargs.get("report_id"):
            return [AllowAny()]
        return super().get_permissions()

    @extend_schema(operation_id="ai_assistant_thread_logs_list", responses=OpenApiTypes.OBJECT)
    def get(self, request, thread_id: str, report_id: str = ""):
        if report_id:
            return AssistantThreadLogFileView().get(request, thread_id, report_id)
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        return Response(api.list_thread_logs(thread))

    @extend_schema(
        operation_id="ai_assistant_thread_log_ticket", request=None, responses=OpenApiTypes.OBJECT
    )
    def post(self, request, thread_id: str, report_id: str = ""):
        return AssistantThreadLogFileView().post(request, thread_id, report_id)


class AssistantThreadLogFileView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="ai_assistant_thread_log_file",
        responses={(200, "text/html"): OpenApiTypes.BINARY},
    )
    def get(self, request, thread_id: str, report_id: str):
        thread = api.get_thread(thread_id)
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        if thread.status == "running":
            return Response({"message": "还在写"}, status=status.HTTP_409_CONFLICT)
        if not api.is_safe_report_id(report_id):
            return Response({"message": "日志不存在"}, status=status.HTTP_404_NOT_FOUND)
        from backend.apps.ai_assistant.services.log_ticket import LogTicketError, consume_log_ticket

        try:
            consume_log_ticket(str(request.GET.get("ticket") or ""), thread_id, report_id)
        except LogTicketError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_401_UNAUTHORIZED)
        path = api.resolve_thread_report(thread, report_id)
        if path is None or not path.is_file():
            return Response({"message": "日志不存在"}, status=status.HTTP_404_NOT_FOUND)
        from django.http import FileResponse

        return FileResponse(path.open("rb"), content_type="text/html")

    @extend_schema(request=None, responses=OpenApiTypes.OBJECT)
    def post(self, request, thread_id: str, report_id: str = ""):
        thread = api.get_thread(thread_id)
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        if thread.status == "running" or not report_id:
            return Response({"message": "还在写"}, status=status.HTTP_409_CONFLICT)
        from backend.apps.ai_assistant.services.log_ticket import issue_log_ticket

        return Response({"ticket": issue_log_ticket(thread_id, report_id)})


class AssistantThreadStreamView(APIView):
    @extend_schema(operation_id="ai_assistant_thread_stream", responses=OpenApiTypes.OBJECT)
    def get(self, request, thread_id: str):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        try:
            after = max(0, int(request.query_params.get("after") or 0))
        except (TypeError, ValueError):
            after = 0
        try:
            wait = max(0, min(20, int(request.query_params.get("wait") or 0)))
        except (TypeError, ValueError):
            wait = 0
        deadline = time.monotonic() + wait
        while True:
            rows, seq = api.read_thread_stream(thread, after)
            if rows or wait == 0:
                break
            from backend.apps.ai_assistant.models import AIAssistantThread

            try:
                thread.refresh_from_db(fields=["status"])
            except AIAssistantThread.DoesNotExist:
                break
            if thread.status != "running":
                rows, seq = api.read_thread_stream(thread, after)
                break
            if time.monotonic() >= deadline:
                break
            time.sleep(0.2)
        return Response(
            {
                "thread_id": thread.thread_id,
                "status": thread.status,
                "seq": seq,
                "rows": rows,
            }
        )


class AssistantThreadDetailView(APIView):
    @extend_schema(operation_id="ai_assistant_thread_detail", responses=OpenApiTypes.OBJECT)
    def get(self, request, thread_id: str):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        if api.interrupt_if_stale(thread):
            thread.refresh_from_db(fields=["status", "updated_at"])
        limit_raw = request.query_params.get("limit")
        if limit_raw:
            try:
                limit = max(1, min(100, int(limit_raw)))
            except (TypeError, ValueError):
                limit = 50
            before_raw = request.query_params.get("before") or "0"
            try:
                before = max(0, int(before_raw))
            except (TypeError, ValueError):
                before = 0
            page = api.message_page(thread, before=before, limit=limit)
            return Response(
                {
                    "thread_id": thread.thread_id,
                    "status": thread.status,
                    "closed_at": thread.closed_at,
                    "messages": page["messages"],
                    "has_more": page["has_more"],
                    "next_before": page["next_before"],
                }
            )
        return Response(
            {
                "thread_id": thread.thread_id,
                "status": thread.status,
                "closed_at": thread.closed_at,
                "messages": api.message_rows(thread),
                "has_more": False,
                "next_before": 0,
            }
        )

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def patch(self, request, thread_id: str):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        title = str(request.data.get("title") or "").strip()
        api.rename_thread(thread, title)
        return Response({"thread_id": thread.thread_id, "title": thread.title})

    @extend_schema(
        operation_id="ai_assistant_thread_send",
        request=OpenApiTypes.OBJECT,
        responses=OpenApiTypes.OBJECT,
    )
    def post(self, request, thread_id: str):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        raw_ids = request.data.get("attachment_ids") or []
        if not isinstance(raw_ids, list):
            raise ValidationError("附件参数格式错误")
        try:
            attachment_ids = [int(item) for item in raw_ids]
        except (TypeError, ValueError) as exc:
            raise ValidationError("附件参数格式错误") from exc
        content = str(request.data.get("content") or "").strip()
        if not content and not attachment_ids:
            raise ValidationError("消息不能为空")
        if thread.status == "running":
            return Response({"message": "这一轮还在跑"}, status=status.HTTP_409_CONFLICT)
        try:
            api.send_message(
                thread,
                content,
                attachment_ids,
                user_id=_user_id(request),
                assistant_id=str(request.data.get("assistant_id") or "").strip(),
            )
        except api.ThreadBusyError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_409_CONFLICT)
        except api.AttachmentRejectedError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except api.AssistantRoleMissingError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response(
            {"thread_id": thread.thread_id, "status": "running"}, status=status.HTTP_202_ACCEPTED
        )

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, thread_id: str):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        api.cancel_thread(thread)
        return Response({"thread_id": thread_id, "status": thread.status})


class AssistantSessionView(APIView):
    @extend_schema(operation_id="ai_assistant_sessions_list", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        user_id = _user_id(request)
        include_closed = str(request.query_params.get("include_closed") or "").lower() in {
            "1",
            "true",
        }
        query = str(request.query_params.get("q") or "").strip()
        limit_raw = request.query_params.get("limit")
        if not limit_raw:
            return Response(
                [
                    {
                        "thread_id": item.thread_id,
                        "status": item.status,
                        "title": item.title,
                        "assistant_id": item.assistant_id,
                        "closed_at": item.closed_at,
                        "updated_at": item.updated_at,
                    }
                    for item in api.list_sessions(
                        user_id, include_closed=include_closed, query=query
                    )
                ]
            )
        try:
            limit = max(1, min(100, int(limit_raw)))
            offset = max(0, int(request.query_params.get("offset") or 0))
        except (TypeError, ValueError):
            limit = 50
            offset = 0
        rows = list(
            api.list_sessions(
                user_id,
                include_closed=include_closed,
                query=query,
                limit=limit + 1,
                offset=offset,
            )
        )
        has_more = len(rows) > limit
        rows = rows[:limit]
        return Response(
            {
                "sessions": [
                    {
                        "thread_id": item.thread_id,
                        "status": item.status,
                        "title": item.title,
                        "assistant_id": item.assistant_id,
                        "closed_at": item.closed_at,
                        "updated_at": item.updated_at,
                    }
                    for item in rows
                ],
                "has_more": has_more,
            }
        )

    @extend_schema(
        operation_id="ai_assistant_sessions_create", request=None, responses=OpenApiTypes.OBJECT
    )
    def post(self, request):
        thread = api.create_thread("", _user_id(request))
        return Response(
            {"thread_id": thread.thread_id, "status": thread.status},
            status=status.HTTP_201_CREATED,
        )


class AssistantThreadAttachmentView(APIView):
    @extend_schema(
        operation_id="ai_assistant_thread_attachment_upload",
        request=OpenApiTypes.BINARY,
        responses=OpenApiTypes.OBJECT,
    )
    def post(self, request, thread_id: str):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        upload = request.FILES.get("file")
        if upload is None:
            raise ValidationError("请选择文件")
        try:
            row = api.save_thread_attachment(thread, upload.name, upload.read())
        except api.AttachmentRejectedError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {"attachment": api.attachment_row(row, thread_id=thread.thread_id)},
            status=status.HTTP_201_CREATED,
        )


class AssistantAttachmentThumbView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="ai_assistant_thread_attachment_thumb", responses=OpenApiTypes.BINARY
    )
    def get(self, request, thread_id: str, attachment_id: int):
        from backend.apps.ai_assistant.services.assistant_attachments import THUMB_SALT

        try:
            value = Signer(salt=THUMB_SALT).unsign(str(request.query_params.get("sig") or ""))
            bound_thread, bound_attachment, expires = value.split(":")
            valid = bound_thread == thread_id and int(bound_attachment) == attachment_id
            valid = valid and int(expires) >= int(time.time())
        except (BadSignature, ValueError):
            valid = False
        if not valid:
            return Response({"message": "凭证无效"}, status=status.HTTP_401_UNAUTHORIZED)
        thread = api.get_thread(thread_id)
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        row = api.find_thread_attachment(thread, attachment_id)
        if row is None or not row.thumb:
            return Response({"message": "缩略图不存在"}, status=status.HTTP_404_NOT_FOUND)
        return HttpResponse(base64.b64decode(row.thumb), content_type="image/jpeg")


class AssistantThreadAttachmentDeleteView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, thread_id: str, attachment_id: int):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        if not api.delete_thread_attachment(thread, attachment_id):
            return Response({"message": "附件不存在"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"attachment_id": attachment_id, "deleted": True})


class AssistantThreadDeleteView(APIView):
    @extend_schema(request=None, responses=OpenApiTypes.OBJECT)
    def post(self, request, thread_id: str):
        thread = _visible_thread(thread_id, _user_id(request))
        if thread is None:
            return Response({"message": "对话栏不存在"}, status=status.HTTP_404_NOT_FOUND)
        api.cancel_thread(thread)
        api.delete_thread(thread)
        return Response({"thread_id": thread_id, "deleted": True})


def _sop_workflow_or_404(workflow_id: int):
    try:
        return api.get_sop_workflow(workflow_id)
    except api.AISopWorkflow.DoesNotExist as exc:
        raise NotFound("工作流不存在") from exc


class EvalScoreView(APIView):
    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def get(self, request):
        _require_author(request)
        kind = str(request.query_params.get("kind") or "")
        target_id = str(request.query_params.get("target_id") or "")
        limit = int(request.query_params.get("limit") or 20)
        try:
            rows = api.list_eval_scores(kind, target_id, limit=max(1, min(limit, 100)))
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"scores": rows})

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        _require_author(request)
        kind = str(request.data.get("kind") or "")
        target_id = str(request.data.get("target_id") or "")
        source_ref = str(request.data.get("source_ref") or "")
        try:
            detail = api.score_eval_target(
                kind,
                target_id,
                source_ref=source_ref,
                created_by=str(getattr(request, "user_id", "") or ""),
            )
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"score": detail})


class EvalCandidateView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        _require_author(request)
        kind = str(request.query_params.get("kind") or "")
        target_id = str(request.query_params.get("target_id") or "")
        try:
            rows = api.list_eval_candidates(kind, target_id)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"candidates": rows})


class AssistantPublishView(APIView):
    serializer_class = None

    @extend_schema(request=None, responses=OpenApiTypes.OBJECT)
    def post(self, request, assistant_id: str):
        _require_author(request)
        card = api.get_assistant(assistant_id)
        if card is None:
            return Response({"message": "助手不存在"}, status=status.HTTP_404_NOT_FOUND)
        try:
            release = api.publish_assistant(card)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"assistant_id": assistant_id, "version": release.version})


class WorkflowPublishView(APIView):
    serializer_class = None

    @extend_schema(request=None, responses=OpenApiTypes.OBJECT)
    def post(self, request, workflow_id: int):
        _require_author(request)
        try:
            workflow = api.get_sop_workflow(workflow_id)
            release = api.publish_workflow(workflow)
        except api.AISopWorkflow.DoesNotExist as exc:
            raise NotFound("工作流不存在") from exc
        except (api.WorkflowBindingError, ValueError) as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"id": workflow_id, "version": release.version})


class EvalMethodView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        _require_author(request)
        return Response({"methods": api.list_eval_methods()})


class EvalCaseView(APIView):
    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def get(self, request):
        _require_author(request)
        return Response({"cases": api.list_eval_cases()})

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        _require_author(request)
        try:
            row = api.create_eval_case(
                title=str(request.data.get("title") or ""),
                note=str(request.data.get("note") or ""),
                steps=list(request.data.get("steps") or []),
                created_by=str(getattr(request, "user_id", "") or ""),
            )
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"case": row})


class EvalCaseDetailView(APIView):
    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def patch(self, request, case_id: int):
        _require_author(request)
        try:
            row = api.update_eval_case(
                case_id,
                title=str(request.data.get("title") or ""),
                note=request.data.get("note"),
                enabled=request.data.get("enabled"),
                steps=request.data.get("steps"),
            )
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        return Response({"case": row})

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, case_id: int):
        _require_author(request)
        try:
            api.delete_eval_case(case_id)
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        return Response({"deleted": case_id})


class EvalReportView(APIView):
    @extend_schema(responses=OpenApiTypes.BINARY)
    def get(self, request, run_id: int):
        _require_author(request)
        from pathlib import Path

        from django.http import FileResponse

        try:
            path = Path(api.eval_report_file(run_id))
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        if not path.is_file():
            raise NotFound("看板文件不存在")
        return FileResponse(path.open("rb"), content_type="text/html")


class EvalSuiteScoreView(APIView):
    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def get(self, request):
        _require_author(request)
        target_id = str(request.query_params.get("target_id") or "")
        limit = int(request.query_params.get("limit") or 20)
        rows = api.list_suite_scores(target_id, limit=max(1, min(limit, 100)))
        return Response({"scores": rows})

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        _require_author(request)
        kind = str(request.data.get("target_kind") or "")
        target_id = str(request.data.get("target_id") or "")
        serial = str(request.data.get("serial") or "")
        case_ids = [str(item) for item in request.data.get("case_ids") or [] if str(item)]
        if kind not in {"assistant", "workflow"} or not target_id:
            raise ValidationError("请选择助手或工作流")
        if not case_ids:
            raise ValidationError("请至少选择一条真题")
        try:
            detail = api.run_suite_eval(
                kind,
                target_id,
                case_ids=case_ids,
                serial=serial,
                owner_id="1",
                created_by=str(getattr(request, "user_id", "") or ""),
            )
        except LookupError as exc:
            raise NotFound(str(exc)) from exc
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        return Response({"score": detail})


class AgentReportView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, run: str, name: str):
        from engines.backend_bridge.reports import REPORT_ROOT

        root = REPORT_ROOT.resolve()
        path = (root / run / name).resolve()
        if (
            path.parent != (root / run).resolve()
            or not path.is_file()
            or path.suffix.lower() != ".html"
        ):
            return Response({"message": "报告不存在"}, status=status.HTTP_404_NOT_FOUND)
        return Response({"run": run, "name": name, "content": path.read_text(encoding="utf-8")})


class SopWorkflowView(APIView):
    @extend_schema(responses=SopWorkflowOutputSerializer(many=True))
    def get(self, request):
        rows = api.list_sop_workflows()
        if not is_assistant_author(_user_id(request)):
            rows = [row for row in rows if row.release_state == "published"]
        return Response(SopWorkflowOutputSerializer(rows, many=True).data)

    @extend_schema(request=SopWorkflowInputSerializer, responses=SopWorkflowOutputSerializer)
    def post(self, request):
        _require_author(request)
        serializer = SopWorkflowInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            workflow = api.create_sop_workflow(
                data["name"],
                data.get("executor_assistant_id") or "",
                data.get("verifier_assistant_id") or "",
                orchestration=data.get("orchestration") or api.ORCHESTRATION_SOP,
                kind=data.get("kind") or api.KIND_UI,
                leader_assistant_id=data.get("leader_assistant_id") or "",
                members=data.get("members") or [],
            )
        except (
            api.WorkflowNameError,
            api.WorkflowAssistantMissingError,
            api.WorkflowPairError,
            api.WorkflowBindingError,
        ) as exc:
            raise ValidationError(str(exc)) from exc
        return Response(SopWorkflowOutputSerializer(workflow).data, status=status.HTTP_201_CREATED)


class SopWorkflowDetailView(APIView):
    @extend_schema(request=SopWorkflowInputSerializer, responses=SopWorkflowOutputSerializer)
    def patch(self, request, workflow_id: int):
        _require_author(request)
        workflow = _sop_workflow_or_404(workflow_id)
        serializer = SopWorkflowInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            workflow = api.update_sop_workflow(
                workflow,
                data["name"],
                data.get("executor_assistant_id") or "",
                data.get("verifier_assistant_id") or "",
                leader_assistant_id=data.get("leader_assistant_id") or "",
                members=data.get("members") or [],
                revision=data.get("revision"),
            )
        except (
            api.WorkflowNameError,
            api.WorkflowAssistantMissingError,
            api.WorkflowPairError,
            api.WorkflowBindingError,
        ) as exc:
            raise ValidationError(str(exc)) from exc
        except ValueError as exc:
            return Response({"message": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response(SopWorkflowOutputSerializer(workflow).data)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, workflow_id: int):
        _require_author(request)
        workflow = _sop_workflow_or_404(workflow_id)
        api.delete_sop_workflow(workflow)
        return Response({"id": workflow_id, "deleted": True})


class ToolCatalogView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        from engines.ae_harness.tools import list_tool_catalog

        return Response(list_tool_catalog())


class SkillCatalogView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        from engines.backend_bridge.skills.registry import list_skills

        return Response(
            [
                {
                    "name": skill.name,
                    "description": skill.description,
                    "category": skill.category,
                    "tools": list(skill.tools),
                }
                for skill in list_skills(include_admin=True)
            ]
        )


class AssistantAvatarView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, assistant_id: str):
        card = _visible_card(assistant_id, _user_id(request))
        return Response({"assistant_id": card.assistant_id, "avatar": card.avatar})


def _require_author(request) -> None:
    if not is_assistant_author(_user_id(request)):
        raise PermissionDenied("Forbidden")


def _assistant_payload(request) -> dict:
    data = request.data.dict() if hasattr(request.data, "dict") else dict(request.data)
    raw_tools = data.get("tools")
    if isinstance(raw_tools, str) and raw_tools:
        data["tools"] = __import__("json").loads(raw_tools)
    raw_skills = data.get("skills")
    if isinstance(raw_skills, str) and raw_skills:
        data["skills"] = __import__("json").loads(raw_skills)
    return data


def _avatar_bytes(request) -> bytes | None:
    upload = request.FILES.get("avatar")
    if upload is None:
        return None
    return upload.read()
