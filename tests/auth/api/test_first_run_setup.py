from __future__ import annotations

import json
import threading

from concurrent.futures import ThreadPoolExecutor

import pytest

from django.contrib.auth.models import User
from django.db import connections
from django.test import Client

pytestmark = [pytest.mark.api, pytest.mark.auth]

SETUP_PATH = "/api/auth/setup/"
LOGIN_PATH = "/api/auth/login/"
DONE_MESSAGE = "平台已完成初始化，请直接登录"
PASSWORD = "root-pass-123"


def _payload(**overrides):
    data = {
        "username": "root",
        "email": "root@example.com",
        "password": PASSWORD,
        "password2": PASSWORD,
    }
    data.update(overrides)
    return data


def _post(client, payload):
    return client.post(SETUP_PATH, data=json.dumps(payload), content_type="application/json")


def _login(client, username, password):
    return client.post(
        LOGIN_PATH,
        data=json.dumps({"username": username, "password": password}),
        content_type="application/json",
    )


@pytest.mark.django_db
def test_setup_status_reflects_superuser_existence():
    client = Client()

    assert client.get(SETUP_PATH).json() == {"status": True, "data": {"needs_setup": True}}

    User.objects.create_user(
        username="normal", password="normal-pass-123", email="normal@example.com"
    )
    assert client.get(SETUP_PATH).json()["data"]["needs_setup"] is True

    admin = User.objects.create_superuser(
        username="root", password=PASSWORD, email="root@example.com"
    )
    assert client.get(SETUP_PATH).json()["data"]["needs_setup"] is False

    admin.is_active = False
    admin.save(update_fields=["is_active"])
    assert client.get(SETUP_PATH).json()["data"]["needs_setup"] is False


@pytest.mark.django_db
def test_first_run_setup_creates_superuser_and_closes_entry():
    client = Client()
    response = _post(client, _payload())

    assert response.status_code == 200
    body = response.json()
    assert body["status"] is True
    data = body["data"]
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["user"]["username"] == "root"
    assert data["user"]["email"] == "root@example.com"

    user = User.objects.get(username="root")
    assert user.is_superuser is True
    assert user.is_staff is True
    assert user.is_active is True
    assert user.email == "root@example.com"
    assert user.password != PASSWORD
    assert user.check_password(PASSWORD) is True

    assert client.get(SETUP_PATH).json()["data"]["needs_setup"] is False

    me = Client().get("/api/auth/me/", HTTP_AUTHORIZATION=f"Bearer {data['access_token']}")
    assert me.status_code == 200
    assert me.json()["data"]["user"]["is_superuser"] is True

    assert _login(Client(), "root", PASSWORD).status_code == 200

    again = _post(
        Client(),
        _payload(
            username="root2",
            email="root2@example.com",
            password="other-pass-123",
            password2="other-pass-123",
        ),
    )
    assert again.status_code == 409
    assert again.json() == {"status": False, "message": DONE_MESSAGE}
    assert User.objects.count() == 1
    assert User.objects.filter(is_superuser=True).count() == 1
    user.refresh_from_db()
    assert user.check_password(PASSWORD) is True


@pytest.mark.django_db
def test_first_run_setup_keeps_existing_normal_user_unchanged():
    alice = User.objects.create_user(
        username="alice", password="alice-pass-123", email="alice@example.com"
    )
    original_hash = alice.password

    response = _post(Client(), _payload())

    assert response.status_code == 200
    alice.refresh_from_db()
    assert alice.is_superuser is False
    assert alice.is_staff is False
    assert alice.is_active is True
    assert alice.email == "alice@example.com"
    assert alice.password == original_hash
    assert User.objects.filter(is_superuser=True).count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("payload", "message"),
    [
        (_payload(password="123", password2="123"), "密码至少 6 位"),
        (_payload(password2="other-pass-123"), "两次密码不一致"),
        (_payload(email="not-an-email"), "邮箱格式不正确"),
        (_payload(username="ab"), "用户名至少 3 个字符"),
    ],
)
def test_invalid_setup_payload_is_rejected_without_writes(payload, message):
    response = _post(Client(), payload)

    assert response.status_code == 400
    body = response.json()
    assert body["status"] is False
    assert body["message"] == message
    assert User.objects.count() == 0
    assert Client().get(SETUP_PATH).json()["data"]["needs_setup"] is True


@pytest.mark.django_db
def test_setup_rejected_when_inactive_superuser_exists_with_normal_user():
    admin = User.objects.create_superuser(
        username="root", password=PASSWORD, email="root@example.com"
    )
    admin.is_active = False
    admin.save(update_fields=["is_active"])
    alice = User.objects.create_user(
        username="alice", password="alice-pass-123", email="alice@example.com"
    )
    original_hash = alice.password

    response = _post(
        Client(),
        _payload(
            username="another",
            email="another@example.com",
            password="another-pass-123",
            password2="another-pass-123",
        ),
    )

    assert response.status_code == 409
    assert response.json() == {"status": False, "message": DONE_MESSAGE}
    assert User.objects.count() == 2
    assert User.objects.filter(is_superuser=True).count() == 1
    alice.refresh_from_db()
    assert alice.is_superuser is False
    assert alice.is_staff is False
    assert alice.is_active is True
    assert alice.password == original_hash
    admin.refresh_from_db()
    assert admin.check_password(PASSWORD) is True


@pytest.mark.django_db
def test_setup_does_not_promote_normal_user_with_same_username():
    alice = User.objects.create_user(
        username="alice", password="alice-pass-123", email="alice@example.com"
    )
    original_hash = alice.password

    response = _post(
        Client(),
        _payload(
            username="alice",
            email="hijack@example.com",
            password="another-pass-123",
            password2="another-pass-123",
        ),
    )

    assert response.status_code == 409
    assert response.json() == {"status": False, "message": "用户名已存在"}
    alice.refresh_from_db()
    assert alice.is_superuser is False
    assert alice.is_staff is False
    assert alice.is_active is True
    assert alice.email == "alice@example.com"
    assert alice.password == original_hash
    assert alice.check_password("another-pass-123") is False
    assert User.objects.filter(is_superuser=True).count() == 0
    assert Client().get(SETUP_PATH).json()["data"]["needs_setup"] is True


@pytest.mark.django_db(transaction=True)
def test_concurrent_setup_creates_exactly_one_superuser():
    barrier = threading.Barrier(2)

    def attempt(index: int):
        barrier.wait(timeout=10)
        try:
            return _post(
                Client(),
                _payload(
                    username=f"root{index}",
                    email=f"root{index}@example.com",
                    password=f"root-pass-{index}23",
                    password2=f"root-pass-{index}23",
                ),
            )
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(attempt, [1, 2]))

    assert sorted(response.status_code for response in responses) == [200, 409]
    assert User.objects.filter(is_superuser=True).count() == 1
    rejected = next(response for response in responses if response.status_code == 409)
    assert rejected.json() == {"status": False, "message": DONE_MESSAGE}
