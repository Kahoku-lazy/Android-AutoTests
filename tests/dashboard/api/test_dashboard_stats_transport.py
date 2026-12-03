from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.dashboard import views

pytestmark = [pytest.mark.django_db, pytest.mark.unit]


@pytest.fixture(autouse=True)
def _clear_stats_cache():
    views._STATS_CACHE.clear()
    yield
    views._STATS_CACHE.clear()


@pytest.fixture
def viewer():
    return get_user_model().objects.create_user(username="dash-view", password="x")


def _call(user, headers: dict | None = None):
    request = APIRequestFactory().get("/api/dashboard/stats/", **(headers or {}))
    force_authenticate(request, user=user)
    return views.DashboardStatsAPIView.as_view()(request)


def test_stats_conditional_request_flow(viewer):
    first = _call(viewer)

    assert first.status_code == 200
    assert first["ETag"].startswith('"')
    assert isinstance(first.data["recent_activities"], list)

    etag = first["ETag"]
    second = _call(viewer, headers={"HTTP_IF_NONE_MATCH": etag})
    assert second.status_code == 304
    assert second.content == b""

    stale = _call(viewer, headers={"HTTP_IF_NONE_MATCH": '"stale-value"'})
    assert stale.status_code == 200
    assert stale["ETag"] == etag


def test_stats_reuses_aggregation_within_window(viewer):
    first = _call(viewer)
    second = _call(viewer)

    assert second.status_code == 200
    assert first.data["last_updated"] == second.data["last_updated"]


def test_stats_cache_is_per_user(viewer):
    operator = get_user_model().objects.create_superuser(username="dash-ops", password="x")

    as_operator = _call(operator)
    as_viewer = _call(viewer)

    assert as_operator.status_code == 200
    assert as_viewer.status_code == 200
    assert set(as_operator.data) == set(as_viewer.data)
    assert "ops" not in as_operator.data
