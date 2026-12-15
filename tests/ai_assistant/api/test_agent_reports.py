from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from django.test import Client

from backend.shared.auth.jwt_auth import create_access_token

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def test_legacy_agent_report_route_is_gone():
    owner = get_user_model().objects.create_user(username="report-owner", password="x")
    client = Client(HTTP_AUTHORIZATION="Bearer " + create_access_token(str(owner.pk)))
    legacy_path = "/api/ai/agent-reports/20261203_190000/report.html/"

    response = client.get(legacy_path)

    assert response.status_code == 404
