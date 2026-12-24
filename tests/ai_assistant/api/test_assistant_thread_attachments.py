from __future__ import annotations

import shutil
import uuid

from io import BytesIO
from pathlib import Path

import pytest

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.models import AIAssistant, AIAssistantAttachment, AIAssistantThread
from backend.apps.ai_assistant.services.assistant_attachments import (
    attachment_dir,
    build_turn_input,
)
from backend.apps.ai_assistant.views_drf import (
    AssistantAttachmentThumbView,
    AssistantThreadAttachmentView,
    AssistantThreadDeleteView,
    AssistantThreadDetailView,
)
from backend.apps.model_config.models import AIModelConfig, AIModelSource

pytestmark = [pytest.mark.django_db, pytest.mark.api]

REQUIREMENT = "# 开机需求\n\n开关按键（按压触发）：单击后机器开启，恢复至断电前状态。"
REPO_ROOT = Path(__file__).resolve().parents[3]


def _user(name: str = "attach-user"):
    return get_user_model().objects.create_user(username=name, password="pass")


def _card() -> AIAssistant:
    source, _ = AIModelSource.objects.get_or_create(
        name="DEEPSEEK",
        defaults={
            "credential_type": "deepseek_credential",
            "api_key_env": "DEEPSEEK_API_KEY",
            "connection": {"base_url": "https://api.deepseek.com"},
            "kinds": ["chat"],
        },
    )
    config, _ = AIModelConfig.objects.get_or_create(
        source=source,
        model_name="deepseek-flash",
        defaults={"provider": "deepseek"},
    )
    return AIAssistant.objects.create(
        assistant_id="20261201_ATT",
        display_name="小助",
        marker="teal",
        model_config=config,
        system_prompt="提示词",
        agent_kind="executor",
        tools=[],
        release_state="published",
    )


def _thread(thread_id: str = "attach-lane", user=None) -> AIAssistantThread:
    card = _card()
    owner = user or _user()
    return AIAssistantThread.objects.create(
        thread_id=thread_id,
        assistant_id=card.assistant_id,
        title="附件栏",
        user_id=str(owner.id),
    )


def _request(user, method: str, path: str, data=None, files=None):
    factory = APIRequestFactory()
    if files:
        request = getattr(factory, method)(path, data or {}, format="multipart")
        for field, uploaded in files.items():
            request.FILES[field] = uploaded
    else:
        request = getattr(factory, method)(path, data or {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return request


def _upload(user, thread: AIAssistantThread, name: str, body: bytes):
    request = _request(
        user,
        "post",
        f"/api/ai/assistants/threads/{thread.thread_id}/attachments/",
        files={"file": SimpleUploadedFile(name, body)},
    )
    return AssistantThreadAttachmentView.as_view()(request, thread_id=thread.thread_id)


def _send(user, thread: AIAssistantThread, content: str, attachment_ids: list[int]):
    request = _request(
        user,
        "post",
        f"/api/ai/assistants/threads/{thread.thread_id}/",
        {"content": content, "attachment_ids": attachment_ids},
    )
    return AssistantThreadDetailView.as_view()(request, thread_id=thread.thread_id)


def _detail(user, thread: AIAssistantThread):
    request = _request(user, "get", f"/api/ai/assistants/threads/{thread.thread_id}/")
    return AssistantThreadDetailView.as_view()(request, thread_id=thread.thread_id)


@pytest.fixture
def media(settings):
    root = REPO_ROOT / "temps" / f"attach-test-{uuid.uuid4().hex}"
    root.mkdir(parents=True, exist_ok=True)
    settings.MEDIA_ROOT = root
    try:
        yield root
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_document_attachment_roundtrip(media):
    user = _user()
    thread = _thread(user=user)

    uploaded = _upload(user, thread, "开机需求.md", REQUIREMENT.encode("utf-8"))
    assert uploaded.status_code == 201
    attachment_id = uploaded.data["attachment"]["id"]
    assert uploaded.data["attachment"]["kind"] == "document"

    sent = _send(user, thread, "按这份需求拆模块", [attachment_id])
    assert sent.status_code == 202

    detail = _detail(user, thread)
    assert detail.status_code == 200
    message = detail.data["messages"][0]
    assert message["content"] == "按这份需求拆模块"
    assert [item["name"] for item in message["attachments"]] == ["开机需求.md"]

    row = AIAssistantAttachment.objects.get(pk=attachment_id)
    assert row.message_id is not None
    assert row.size == len(REQUIREMENT.encode("utf-8"))
    assert (attachment_dir(thread.thread_id) / row.stored_name).is_file()

    composed = build_turn_input(message["content"], [row])
    assert "按这份需求拆模块" in composed
    assert "开关按键（按压触发）" in composed
    assert "内容已截断" not in composed


def test_attachment_rejects_unsupported_and_foreign_files(media):
    user = _user("attach-user-b")
    thread = _thread("attach-a", user=user)
    other = AIAssistantThread.objects.create(
        thread_id="attach-b",
        assistant_id=thread.assistant_id,
        title="另一栏",
        user_id=str(user.id),
    )

    rejected = _upload(user, thread, "payload.exe", b"MZ")
    assert rejected.status_code == 400
    assert AIAssistantAttachment.objects.count() == 0

    uploaded = _upload(user, thread, "需求.md", REQUIREMENT.encode("utf-8"))
    cross = _send(user, other, "借用附件", [uploaded.data["attachment"]["id"]])
    assert cross.status_code in (400, 404)
    assert not other.messages.exists()

    missing = _send(user, thread, "不存在的附件", [9999])
    assert missing.status_code == 400
    assert not thread.messages.exists()


def test_delete_thread_removes_attachment_files(media):
    user = _user("attach-user-c")
    thread = _thread("attach-del", user=user)
    uploaded = _upload(user, thread, "需求.md", REQUIREMENT.encode("utf-8"))
    row = AIAssistantAttachment.objects.get(pk=uploaded.data["attachment"]["id"])
    path = attachment_dir(thread.thread_id) / row.stored_name
    assert path.is_file()

    request = _request(user, "post", f"/api/ai/assistants/threads/{thread.thread_id}/delete/")
    response = AssistantThreadDeleteView.as_view()(request, thread_id=thread.thread_id)

    assert response.status_code == 200
    assert not AIAssistantAttachment.objects.filter(pk=row.pk).exists()
    assert not path.exists()


def test_foreign_user_cannot_upload_attachment(media):
    owner = _user("attach-owner")
    other = _user("attach-other")
    thread = _thread("attach-owner-lane", user=owner)
    response = _upload(other, thread, "需求.md", "内容".encode("utf-8"))
    assert response.status_code == 404
    assert AIAssistantAttachment.objects.count() == 0


def _png() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (10, 10), (220, 40, 40)).save(buffer, format="PNG")
    return buffer.getvalue()


def test_image_attachment_uses_signed_thumb_url(media):
    user = _user("attach-image")
    thread = _thread("image-lane", user=user)

    uploaded = _upload(user, thread, "截图.png", _png())
    assert uploaded.status_code == 201
    attachment = uploaded.data["attachment"]
    assert attachment["kind"] == "image"
    assert attachment["thumb"]
    assert attachment["thumb_url"].startswith(
        f"/api/ai/assistants/threads/{thread.thread_id}/attachments/{attachment['id']}/thumb/"
    )

    sent = _send(user, thread, "看图", [attachment["id"]])
    assert sent.status_code == 202
    message = _detail(user, thread).data["messages"][0]
    assert message["attachments"][0]["thumb"] == ""
    thumb_url = message["attachments"][0]["thumb_url"]

    request = _request(user, "get", thumb_url)
    response = AssistantAttachmentThumbView.as_view()(
        request,
        thread_id=thread.thread_id,
        attachment_id=attachment["id"],
    )
    assert response.status_code == 200
    assert response["Content-Type"] == "image/jpeg"
    assert response.content.startswith(b"\xff\xd8")

    tampered = _request(user, "get", thumb_url.replace("sig=", "sig=x"))
    denied = AssistantAttachmentThumbView.as_view()(
        tampered,
        thread_id=thread.thread_id,
        attachment_id=attachment["id"],
    )
    assert denied.status_code == 401


def test_oversized_pixel_image_is_rejected(media, monkeypatch):
    from backend.apps.ai_assistant.services import assistant_attachments

    monkeypatch.setattr(assistant_attachments, "MAX_IMAGE_PIXELS", 10)
    user = _user("attach-big")
    thread = _thread("big-lane", user=user)

    uploaded = _upload(user, thread, "大图.png", _png())

    assert uploaded.status_code == 400
    assert "像素过大" in str(uploaded.data)
    assert AIAssistantAttachment.objects.filter(thread=thread).count() == 0


def test_sent_attachment_cannot_be_claimed_again(media):
    user = _user("attach-claim")
    thread = _thread("claim-lane", user=user)
    uploaded = _upload(user, thread, "需求.md", REQUIREMENT.encode("utf-8"))
    attachment_id = uploaded.data["attachment"]["id"]
    assert _send(user, thread, "看附件", [attachment_id]).status_code == 202

    AIAssistantThread.objects.filter(pk=thread.pk).update(status=AIAssistantThread.STATUS_IDLE)
    thread.refresh_from_db()
    again = _send(user, thread, "再看一次", [attachment_id])

    assert again.status_code == 400
    assert "已经发送过" in str(again.data)
    assert AIAssistantAttachment.objects.get(pk=attachment_id).message_id is not None


def test_failed_insert_leaves_no_orphan_file(media, monkeypatch):
    from backend.apps.ai_assistant.services import assistant_attachments

    user = _user("attach-orphan")
    thread = _thread("orphan-lane", user=user)

    def boom(*args, **kwargs):
        raise RuntimeError("insert failed")

    monkeypatch.setattr(type(AIAssistantAttachment.objects), "create", boom)
    with pytest.raises(RuntimeError):
        assistant_attachments.save_attachment(thread, "需求.md", REQUIREMENT.encode("utf-8"))

    folder = attachment_dir(thread.thread_id)
    assert list(folder.glob("*")) == []
