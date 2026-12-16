from __future__ import annotations

from typing import Any

from django.db import IntegrityError, transaction
from django.db.models import Case, Count, IntegerField, OuterRef, Subquery, When
from django.db.models.functions import Coalesce

from backend.shared.users import resolve_username, usernames_by_id
from utils.logs import backend_log

from .models import (
    LIBRARY_AUTOMATION,
    LIBRARY_FUNCTIONAL,
    LIBRARY_KIND_CHOICES,
    AutomationCase,
    CaseProject,
    FunctionalCase,
)

__all__ = [
    "ConflictError",
    "create_project",
    "delete_project",
    "get_project",
    "list_projects",
    "serialize_project",
    "update_project",
]

_KINDS = {item[0] for item in LIBRARY_KIND_CHOICES}
_NAME_LIMIT = 200
_DESCRIPTION_LIMIT = 500


class ConflictError(Exception):
    def __init__(self, message: str):
        self.log = backend_log
        self.message = message
        super().__init__(message)


def _case_count(obj: CaseProject) -> int:
    annotated = getattr(obj, "case_count", None)
    if annotated is not None:
        return int(annotated)
    if obj.library_kind == LIBRARY_AUTOMATION:
        return obj.automation_cases.count()
    return obj.functional_cases.count()


def serialize_project(obj: CaseProject, creator_name: str | None = None) -> dict[str, Any]:
    if creator_name is None:
        creator_name = resolve_username(obj.created_by)
    return {
        "id": obj.id,
        "name": obj.name,
        "description": obj.description,
        "library_kind": obj.library_kind,
        "created_by": obj.created_by,
        "created_by_name": creator_name or str(obj.created_by or ""),
        "created_at": obj.created_at.isoformat() if obj.created_at else "",
        "updated_at": obj.updated_at.isoformat() if obj.updated_at else "",
        "case_count": _case_count(obj),
        "case_limit": 999,
    }


def _case_total_subquery(model):
    return Subquery(
        model.objects.filter(project=OuterRef("pk"))
        .values("project")
        .annotate(total=Count("id"))
        .values("total")[:1],
        output_field=IntegerField(),
    )


def list_projects(*, user_id: str, include_all: bool = False) -> list[dict[str, Any]]:
    qs = (
        CaseProject.objects.all() if include_all else CaseProject.objects.filter(created_by=user_id)
    )
    qs = qs.annotate(
        case_count=Case(
            When(
                library_kind=LIBRARY_AUTOMATION,
                then=Coalesce(_case_total_subquery(AutomationCase), 0),
            ),
            default=Coalesce(_case_total_subquery(FunctionalCase), 0),
            output_field=IntegerField(),
        )
    ).order_by("-created_at")
    projects = list(qs)
    names = usernames_by_id({project.created_by for project in projects})
    result = []
    for project in projects:
        creator = names.get(str(project.created_by)) or str(project.created_by or "")
        result.append(serialize_project(project, creator))
    return result


def get_project(*, project_id: int, user_id: str, include_all: bool = False) -> CaseProject | None:
    if include_all:
        return CaseProject.objects.filter(id=project_id).first()
    return CaseProject.objects.filter(id=project_id, created_by=user_id).first()


def create_project(
    *,
    name: str,
    library_kind: str,
    description: str = "",
    user_id: str,
) -> dict[str, Any]:
    name = (name or "").strip()
    if not name:
        raise ValueError("项目名称不能为空")
    if len(name) > _NAME_LIMIT:
        raise ValueError(f"项目名称不能超过 {_NAME_LIMIT} 字")
    description = (description or "").strip()
    if len(description) > _DESCRIPTION_LIMIT:
        raise ValueError(f"项目描述不能超过 {_DESCRIPTION_LIMIT} 字")
    if library_kind not in _KINDS:
        raise ValueError("库类型无效，可选：automation / functional")
    try:
        with transaction.atomic():
            obj = CaseProject.objects.create(
                name=name,
                description=description,
                library_kind=library_kind,
                created_by=user_id,
            )
    except IntegrityError as exc:
        raise ConflictError("同名项目已存在") from exc
    return serialize_project(obj)


def update_project(
    *,
    project_id: int,
    user_id: str,
    name: str | None = None,
    description: str | None = None,
    library_kind: str | None = None,
    include_all: bool = False,
) -> dict[str, Any]:
    obj = get_project(project_id=project_id, user_id=user_id, include_all=include_all)
    if obj is None:
        raise LookupError("项目不存在")
    if library_kind is not None and library_kind != obj.library_kind:
        raise ConflictError("库类型创建后不可修改")
    if name is not None:
        name = name.strip()
        if not name:
            raise ValueError("项目名称不能为空")
        if len(name) > _NAME_LIMIT:
            raise ValueError(f"项目名称不能超过 {_NAME_LIMIT} 字")
        obj.name = name
    if description is not None:
        description = description.strip()
        if len(description) > _DESCRIPTION_LIMIT:
            raise ValueError(f"项目描述不能超过 {_DESCRIPTION_LIMIT} 字")
        obj.description = description
    try:
        obj.save()
    except IntegrityError as exc:
        raise ConflictError("同名项目已存在") from exc
    return serialize_project(obj)


def delete_project(*, project_id: int, user_id: str, include_all: bool = False) -> None:
    obj = get_project(project_id=project_id, user_id=user_id, include_all=include_all)
    if obj is None:
        raise LookupError("项目不存在")
    obj.delete()


def project_case_model(project: CaseProject):
    from .models import AutomationCase, FunctionalCase

    if project.library_kind == LIBRARY_AUTOMATION:
        return AutomationCase
    if project.library_kind == LIBRARY_FUNCTIONAL:
        return FunctionalCase
    raise ValueError("库类型无效")
