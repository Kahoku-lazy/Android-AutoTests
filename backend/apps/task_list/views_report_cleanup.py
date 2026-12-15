from __future__ import annotations

from pathlib import Path

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from engines.backend_bridge import reports as report_paths
from engines.backend_bridge.reports import artifacts
from utils.logs import backend_log

from . import api

REPORT_TAG = "reports"
_MAX_ITEMS = 200


def _text(value: object) -> str:
    return str(value or "")


class ReportDeleteAPIView(APIView):
    @extend_schema(
        tags=[REPORT_TAG],
        operation_id="report_delete",
        request=OpenApiTypes.OBJECT,
        responses=OpenApiTypes.OBJECT,
    )
    def post(self, request):
        from backend.apps.ai_assistant import api as assistant_api

        items = request.data.get("items") if isinstance(request.data, dict) else None
        if not isinstance(items, list) or not items:
            raise ValidationError("缺少要删除的报告")
        if len(items) > _MAX_ITEMS:
            raise ValidationError(f"一次最多删除 {_MAX_ITEMS} 份报告")

        failed = 0
        sop_items: list[tuple[str, str]] = []
        agent_items: list[tuple[str, str]] = []
        seen: set[tuple[str, str, str]] = set()
        for item in items:
            if not isinstance(item, dict):
                failed += 1
                continue
            is_agent = _text(item.get("source") or "sop") == "agent"
            if is_agent:
                key = ("agent", _text(item.get("thread_id")), _text(item.get("report_id")))
                bucket = agent_items
            else:
                key = ("sop", _text(item.get("run")), _text(item.get("name")))
                bucket = sop_items
            if not key[1] or not key[2]:
                failed += 1
                continue
            if key in seen:
                continue
            seen.add(key)
            bucket.append((key[1], key[2]))

        located = api.locate_report_tasks(sop_items) if sop_items else {}
        agent_located = assistant_api.locate_report_messages(agent_items) if agent_items else {}

        deleted = 0
        for run, name in sop_items:
            tasks = located.get(api.report_locator_key(run, name), [])
            if not tasks or not all(api.report_deletable(task) for task in tasks):
                failed += 1
                continue
            try:
                artifacts.delete_sop_report(run, name)
            except (OSError, ValueError) as exc:
                backend_log.warning("删除报告失败 %s/%s: %s", run, name, exc)
                failed += 1
                continue
            detached = api.detach_report_locators([task.id for task in tasks])
            if not detached:
                backend_log.warning("报告定位未解绑 %s/%s", run, name)
                failed += 1
                continue
            deleted += 1

        for thread_id, report_id in agent_items:
            hits = agent_located.get((thread_id, report_id), [])
            if not hits:
                failed += 1
                continue
            removed = True
            for assistant_id, thread, report in hits:
                try:
                    artifacts.delete_agent_report(assistant_id, thread, report)
                except (OSError, ValueError) as exc:
                    backend_log.warning("删除智能体报告失败 %s/%s: %s", thread, report, exc)
                    removed = False
                    break
            if not removed:
                failed += 1
                continue
            assistant_api.detach_reports([(thread_id, report_id)])
            deleted += 1

        return Response({"deleted": deleted, "failed": failed})


class ReportClearAPIView(APIView):
    @extend_schema(
        tags=[REPORT_TAG],
        operation_id="report_clear",
        request=None,
        responses=OpenApiTypes.OBJECT,
    )
    def post(self, request):
        from backend.apps.ai_assistant import api as assistant_api

        triples = assistant_api.report_locator_triples()
        pairs = api.report_locator_pairs()
        located = api.locate_report_tasks(pairs) if pairs else {}

        protected = {Path(report_paths.REPORT_ROOT).resolve() / run for run, _name in pairs}
        protected.update(
            Path(report_paths.ASSISTANT_LOG_ROOT).resolve() / assistant / thread / report
            for assistant, thread, report in triples
        )
        _removed, failed = artifacts.clear_reports(skip=protected)

        deleted = 0
        for assistant_id, thread_id, report_id in triples:
            try:
                artifacts.delete_agent_report(assistant_id, thread_id, report_id)
            except (OSError, ValueError) as exc:
                backend_log.warning("清空智能体报告失败 %s/%s: %s", thread_id, report_id, exc)
                failed += 1
                continue
            assistant_api.detach_reports([(thread_id, report_id)])
            deleted += 1

        for (run, stem), tasks in located.items():
            try:
                artifacts.delete_sop_report(run, stem)
            except (OSError, ValueError) as exc:
                backend_log.warning("清空报告失败 %s/%s: %s", run, stem, exc)
                failed += 1
                continue
            api.detach_report_locators([task.id for task in tasks])
            deleted += 1

        return Response({"deleted": deleted, "failed": failed})
