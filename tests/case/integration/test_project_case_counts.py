from __future__ import annotations

import pytest

from backend.apps.case_manager.api_projects import list_projects
from backend.apps.case_manager.models import (
    LIBRARY_AUTOMATION,
    LIBRARY_FUNCTIONAL,
    AutomationCase,
    CaseProject,
    FunctionalCase,
)

pytestmark = [pytest.mark.django_db, pytest.mark.integration]


def _seed_cases(model, project, count: int) -> None:
    for index in range(count):
        model.objects.create(
            id=f"{model.__name__}-{project.id}-{index}",
            project=project,
            title=f"用例 {index}",
            business_type="appliance",
        )


def test_project_case_count_counts_only_its_own_table():
    automation_project = CaseProject.objects.create(
        name="自动化项目", library_kind=LIBRARY_AUTOMATION, created_by="1"
    )
    functional_project = CaseProject.objects.create(
        name="功能项目", library_kind=LIBRARY_FUNCTIONAL, created_by="1"
    )
    _seed_cases(AutomationCase, automation_project, 3)
    _seed_cases(FunctionalCase, functional_project, 5)

    counts = {row["name"]: row["case_count"] for row in list_projects(user_id="1")}

    assert counts["自动化项目"] == 3
    assert counts["功能项目"] == 5


def test_mixed_project_count_is_neither_product_nor_sum():
    project = CaseProject.objects.create(
        name="混合项目", library_kind=LIBRARY_AUTOMATION, created_by="1"
    )
    _seed_cases(AutomationCase, project, 3)
    _seed_cases(FunctionalCase, project, 5)

    counts = {row["name"]: row["case_count"] for row in list_projects(user_id="1")}

    assert counts["混合项目"] == 3
