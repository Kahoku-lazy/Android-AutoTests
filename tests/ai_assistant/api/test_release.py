from __future__ import annotations

import pytest

from django.contrib.auth import get_user_model
from rest_framework.test import APIRequestFactory, force_authenticate

from backend.apps.ai_assistant.api import grant_assistant_author
from backend.apps.ai_assistant.models import (
    AIAssistant,
    AISopWorkflow,
    AssistantRelease,
)
from backend.apps.ai_assistant.views_drf import (
    AssistantPublishView,
    AssistantViewSet,
    WorkflowPublishView,
)
from backend.apps.model_config.models import AIModelConfig, AIModelSource

pytestmark = [pytest.mark.django_db, pytest.mark.api]


def _config(prompt: str = "第一版提示词") -> AIModelConfig:
    source, _ = AIModelSource.objects.get_or_create(
        name="DEEPSEEK",
        defaults={
            "credential_type": "deepseek_credential",
            "api_key_env": "DEEPSEEK_API_KEY",
            "connection": {"base_url": "https://api.deepseek.com"},
            "kinds": ["chat"],
        },
    )
    return AIModelConfig.objects.create(
        provider="deepseek",
        source=source,
        model_name=f"model-{prompt}",
    )


def _payload(config: AIModelConfig, **overrides):
    payload = {
        "display_name": "小助",
        "model_config_id": config.id,
        "system_prompt": "第一版提示词",
        "agent_kind": "executor",
        "tools": [],
    }
    payload.update(overrides)
    return payload


def _user(name: str, *, author: bool = False):
    user = get_user_model().objects.create_user(username=name, password="pass", is_superuser=author)
    if author:
        grant_assistant_author(user.id)
    return user


def _call(user, method: str, data=None, *, assistant_id=None, action="list"):
    factory = APIRequestFactory()
    request = getattr(factory, method)("/api/ai/assistants/", data or {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    if assistant_id and method == "get":
        return AssistantViewSet.as_view({"get": "retrieve"})(request, assistant_id=assistant_id)
    if assistant_id and method == "patch":
        return AssistantViewSet.as_view({"patch": "partial_update"})(
            request, assistant_id=assistant_id
        )
    return AssistantViewSet.as_view({"get": action, "post": "create"})(request)


def _publish(user, assistant_id: str):
    factory = APIRequestFactory()
    request = factory.post(f"/api/ai/assistants/{assistant_id}/publish/", {}, format="json")
    request.user_id = str(user.id)
    force_authenticate(request, user=user)
    return AssistantPublishView.as_view()(request, assistant_id=assistant_id)


def test_plain_user_cannot_see_draft_author_can():
    config = _config()
    author = _user("release-author", author=True)
    plain = _user("release-plain")
    created = _call(author, "post", _payload(config, display_name="草稿助手"))
    assert created.status_code == 201
    assistant_id = created.data["assistant_id"]

    hidden = _call(plain, "get", assistant_id=assistant_id)
    visible = _call(author, "get")

    assert hidden.status_code == 404
    assert any(row["assistant_id"] == assistant_id for row in visible.data)


def test_publish_keeps_old_prompt_after_assistant_changes():
    config = _config("发布时的提示词")
    author = _user("release-author-2", author=True)
    created = _call(
        author, "post", _payload(config, display_name="可发布", system_prompt="发布时的提示词")
    )
    assistant_id = created.data["assistant_id"]

    published = _publish(author, assistant_id)

    card = AIAssistant.objects.get(assistant_id=assistant_id)
    card.system_prompt = "改过的提示词"
    card.save(update_fields=["system_prompt"])

    assert published.status_code == 200
    again = _publish(author, assistant_id)
    assert again.status_code == 400
    assert set(published.data) == {"assistant_id", "version"}
    stored = AssistantRelease.objects.get(
        target_kind="assistant", target_id=assistant_id, version=1
    )
    assert stored.payload["system_prompt"] == "发布时的提示词"
    assert "api_key_env" not in stored.payload
    assert "model_name" not in stored.payload
    assert "base_url" not in stored.payload
    assert "api_key" not in stored.payload
    assert "secret" not in stored.payload
    assert AIAssistant.objects.get(assistant_id=assistant_id).release_state == "published"


def test_workflow_publish_does_not_require_scores():
    config = _config()
    author = _user("release-author-flow", author=True)
    created = _call(author, "post", _payload(config, display_name="流程"))
    assistant_id = created.data["assistant_id"]
    card = AIAssistant.objects.get(assistant_id=assistant_id)
    card.release_state = "published"
    card.save(update_fields=["release_state"])
    workflow = AISopWorkflow.objects.create(
        name="发布流程",
        executor_assistant_id=assistant_id,
        verifier_assistant_id=assistant_id,
        orchestration="sop",
    )
    factory = APIRequestFactory()
    request = factory.post(f"/api/ai/sop-workflows/{workflow.id}/publish/", {}, format="json")
    request.user_id = str(author.id)
    force_authenticate(request, user=author)

    response = WorkflowPublishView.as_view()(request, workflow_id=workflow.id)

    assert response.status_code == 200
    assert response.data["version"] == 1


def test_publish_requires_model_config():
    config = _config()
    author = _user("release-author-norole", author=True)
    created = _call(author, "post", _payload(config, display_name="没配置"))
    assistant_id = created.data["assistant_id"]
    card = AIAssistant.objects.get(assistant_id=assistant_id)
    card.model_config = None
    card.save(update_fields=["model_config"])

    published = _publish(author, assistant_id)

    assert published.status_code == 400
    assert "模型配置" in str(published.data)
    assert not AssistantRelease.objects.filter(
        target_kind="assistant", target_id=assistant_id
    ).exists()


def test_workflow_run_name_follows_rename_but_version_keeps_history():
    from backend.apps.ai_assistant import api as assistant_api

    config = _config()
    executor = AIAssistant.objects.create(
        assistant_id="20261118EX1",
        display_name="旧执行名",
        marker="teal",
        model_config=config,
        system_prompt="执行提示词",
        agent_kind="executor",
        tools=[],
        release_state="published",
    )
    verifier = AIAssistant.objects.create(
        assistant_id="20261118VE1",
        display_name="验收名",
        marker="ink",
        model_config=config,
        system_prompt="验收提示词",
        agent_kind="verifier",
        tools=[],
        release_state="published",
    )
    workflow = AISopWorkflow.objects.create(
        name="改名流程",
        executor_assistant_id=executor.assistant_id,
        verifier_assistant_id=verifier.assistant_id,
        orchestration="sop",
        kind="ui_automation",
    )

    release = assistant_api.publish_workflow(workflow)
    assert release.payload["executor"]["run_name"] == "旧执行名"

    executor.display_name = "新执行名"
    executor.save(update_fields=["display_name"])

    resolved = assistant_api.resolve_sop_release(workflow.id, release.version)
    assert resolved["executor"]["run_name"] == "新执行名"
    release.refresh_from_db()
    assert release.payload["executor"]["run_name"] == "旧执行名"


def test_runtime_edit_returns_to_draft_display_name_does_not():
    config = _config()
    author = _user("release-author-3", author=True)
    created = _call(author, "post", _payload(config, display_name="名字"))
    card = AIAssistant.objects.get(assistant_id=created.data["assistant_id"])
    card.release_state = "published"
    card.save(update_fields=["release_state"])

    renamed = _call(
        author,
        "patch",
        {"display_name": "新名字", "revision": card.revision},
        assistant_id=card.assistant_id,
    )
    card.refresh_from_db()
    assert renamed.status_code == 200
    assert card.release_state == "published"

    changed = _call(
        author,
        "patch",
        {"tools": [{"domain": "adb", "preset": "all"}], "revision": card.revision},
        assistant_id=card.assistant_id,
    )
    card.refresh_from_db()
    assert changed.status_code == 200
    assert card.release_state == "draft"


def test_republish_allocates_next_version():
    config = _config("v1")
    author = _user("release-author-v2", author=True)
    created = _call(author, "post", _payload(config, display_name="多版本"))
    assistant_id = created.data["assistant_id"]

    first = _publish(author, assistant_id)
    assert first.status_code == 200
    assert first.data["version"] == 1

    card = AIAssistant.objects.get(assistant_id=assistant_id)
    changed = _call(
        author,
        "patch",
        {"system_prompt": "v2 提示词", "revision": card.revision},
        assistant_id=assistant_id,
    )
    assert changed.status_code == 200
    second = _publish(author, assistant_id)

    assert second.status_code == 200
    assert second.data["version"] == 2
    assert (
        AssistantRelease.objects.filter(target_kind="assistant", target_id=assistant_id).count()
        == 2
    )
