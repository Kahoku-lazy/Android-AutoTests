import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.device_pool.contracts import ConnectionType
from backend.apps.device_pool.models import Device, DeviceLock
from backend.apps.device_pool.views import lock_device

pytestmark = [pytest.mark.api, pytest.mark.django_db, pytest.mark.device_pool]


@pytest.fixture
def owner(db):
    return get_user_model().objects.create_user(username="lock-owner", password="x")


def test_lock_ignores_body_user_and_rejects_anonymous(owner):
    device = Device.objects.create(
        serial="1.2.3.9:5555", status="ONLINE", connection_type=ConnectionType.WIFI
    )
    factory = APIRequestFactory()

    request = factory.post(
        f"/api/devices/{device.serial}/lock/",
        {"locked": True, "user_id": "999"},
        format="json",
    )
    request.user_id = str(owner.id)
    force_authenticate(request, user=owner)

    response = lock_device(request, device.serial)

    assert response.status_code == 200
    device.refresh_from_db()
    assert device.locked_by == str(owner.id)
    assert DeviceLock.objects.filter(device=device, user_id="999").count() == 0
    assert DeviceLock.objects.filter(device=device, user_id=str(owner.id)).count() == 1

    anonymous = factory.post(
        f"/api/devices/{device.serial}/lock/",
        {"locked": True, "user_id": "999"},
        format="json",
    )
    denied = lock_device(anonymous, device.serial)

    assert denied.status_code == 401
    device.refresh_from_db()
    assert device.locked_by == str(owner.id)
