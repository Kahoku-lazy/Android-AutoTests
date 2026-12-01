from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model

from backend.apps.dashboard import views
from backend.apps.dashboard.serializers import DashboardStatsSerializer

pytestmark = [pytest.mark.django_db, pytest.mark.unit]


@pytest.fixture
def viewer():
    return get_user_model().objects.create_user(username="dash-contract", password="x")


def test_payload_keys_match_serializer_for_normal_viewer(viewer):
    payload = views._build_stats_payload(str(viewer.id), False)

    assert set(payload) == set(DashboardStatsSerializer().fields) - {"ops"}


def test_payload_keys_match_serializer_for_operator(viewer):
    payload = views._build_stats_payload(str(viewer.id), True)

    assert set(payload) == set(DashboardStatsSerializer().fields)


def test_serializer_round_trips_the_real_payload(viewer):
    payload = views._build_stats_payload(str(viewer.id), False)

    serialized = DashboardStatsSerializer(instance=payload).data

    assert set(serialized) == set(payload)
    assert serialized["charts"].keys() == {"execution", "ai_tokens", "deepseek_cost", "today_usage"}
    assert serialized["cases"].keys() == {"total", "breakdown"}
