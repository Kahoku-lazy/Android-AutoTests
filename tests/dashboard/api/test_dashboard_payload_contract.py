from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model

from backend.apps.dashboard import views
from backend.apps.dashboard.serializers import DashboardStatsSerializer

pytestmark = [pytest.mark.django_db, pytest.mark.unit]


@pytest.fixture
def viewer():
    return get_user_model().objects.create_user(username="dash-contract", password="x")


def test_payload_keys_match_serializer(viewer):
    payload = views._build_stats_payload(str(viewer.id))

    assert set(payload) == set(DashboardStatsSerializer().fields)


def test_serializer_round_trips_the_real_payload(viewer):
    payload = views._build_stats_payload(str(viewer.id))

    serialized = DashboardStatsSerializer(instance=payload).data

    assert set(serialized) == set(payload)
    assert serialized["charts"].keys() == {"ai_tokens", "deepseek_cost", "workflow_progress"}
    assert serialized["cases"].keys() == {"total", "breakdown"}


def test_model_count_is_reported_for_every_identity(viewer):
    as_viewer = views._build_stats_payload(str(viewer.id))

    assert set(as_viewer["models"]) == {"total"}
    assert "ops" not in as_viewer
