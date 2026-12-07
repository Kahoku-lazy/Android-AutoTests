from __future__ import annotations

import base64
import io
import shutil
import time
import uuid

from pathlib import Path
from urllib.parse import quote

from django.conf import settings
from django.core.signing import Signer
from PIL import Image, UnidentifiedImageError

from backend.apps.ai_assistant.models import (
    AIAssistantAttachment,
    AIAssistantMessage,
    AIAssistantThread,
)
from backend.shared.doc_text import DocumentTextError, extract_document_text
from utils.logs import backend_log

DOCUMENT_SUFFIXES = {
    ".md",
    ".markdown",
    ".txt",
    ".yaml",
    ".yml",
    ".json",
    ".csv",
    ".docx",
    ".pdf",
}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}
MAX_ATTACHMENTS_PER_MESSAGE = 5
MAX_ATTACHMENT_BYTES = 20 * 1024 * 1024
THUMB_EDGE = 320
THUMB_MAX_CHARS = 24 * 1024
DOC_CHARS_PER_ATTACHMENT = 12000
DOC_CHARS_TOTAL = 30000


class AttachmentRejectedError(ValueError):
    pass


def attachment_dir(thread_id: str) -> Path:
    return Path(settings.MEDIA_ROOT) / "assistant_threads" / str(thread_id)


def _safe_name(filename: str) -> str:
    raw = str(filename or "").replace("\\", "/").strip()
    base = Path(raw).name.strip()
    if not base or base in {".", ".."}:
        raise AttachmentRejectedError("非法文件名")
    return base


def _suffix(name: str) -> str:
    return Path(name).suffix.lower()


def _kind_for(name: str) -> str:
    ext = _suffix(name)
    if ext in DOCUMENT_SUFFIXES:
        return AIAssistantAttachment.KIND_DOCUMENT
    if ext in IMAGE_SUFFIXES:
        return AIAssistantAttachment.KIND_IMAGE
    raise AttachmentRejectedError("不支持的类型（只接受图片与 md/txt/yaml/json/csv/docx/pdf）")


def _size_label(size: int) -> str:
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} MB"
    if size >= 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size} B"


def _thumb_for(content: bytes) -> str:
    try:
        image = Image.open(io.BytesIO(content))
        image = image.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise AttachmentRejectedError("图片无法识别") from exc
    image.thumbnail((THUMB_EDGE, THUMB_EDGE))
    encoded = ""
    for quality in (70, 50, 35):
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=quality, optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        if len(encoded) <= THUMB_MAX_CHARS:
            return encoded
    raise AttachmentRejectedError("图片过大，无法生成缩略图")


def _document_text(name: str, content: bytes) -> str:
    try:
        text = extract_document_text(name, content)
    except DocumentTextError as exc:
        raise AttachmentRejectedError(str(exc)) from exc
    if not text.strip():
        raise AttachmentRejectedError("文档没有可读文本（可能是扫描件）")
    return text


def pending_count(thread: AIAssistantThread) -> int:
    return thread.attachments.filter(message__isnull=True).count()


def save_attachment(
    thread: AIAssistantThread, filename: str, content: bytes
) -> AIAssistantAttachment:
    if not content:
        raise AttachmentRejectedError("文件是空的")
    if len(content) > MAX_ATTACHMENT_BYTES:
        raise AttachmentRejectedError("文件过大（单个不超过 20MB）")
    if pending_count(thread) >= MAX_ATTACHMENTS_PER_MESSAGE:
        raise AttachmentRejectedError(f"最多 {MAX_ATTACHMENTS_PER_MESSAGE} 个附件")
    name = _safe_name(filename)
    kind = _kind_for(name)
    text = ""
    thumb = ""
    if kind == AIAssistantAttachment.KIND_DOCUMENT:
        text = _document_text(name, content)
    else:
        thumb = _thumb_for(content)
    folder = attachment_dir(thread.thread_id)
    folder.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}_{name}"
    (folder / stored_name).write_bytes(content)
    return AIAssistantAttachment.objects.create(
        thread=thread,
        name=name,
        kind=kind,
        size=len(content),
        stored_name=stored_name,
        text=text,
        thumb=thumb,
    )


def delete_pending_attachment(thread: AIAssistantThread, attachment_id: int) -> bool:
    row = thread.attachments.filter(pk=attachment_id, message__isnull=True).first()
    if row is None:
        return False
    path = attachment_dir(thread.thread_id) / row.stored_name
    row.delete()
    try:
        path.unlink(missing_ok=True)
    except OSError:
        backend_log.warning("assistant attachment file cleanup failed: %s", path)
    return True


def claim_attachments(
    thread: AIAssistantThread, attachment_ids: list[int]
) -> list[AIAssistantAttachment]:
    ids = [int(item) for item in attachment_ids or []]
    if not ids:
        return []
    if len(ids) > MAX_ATTACHMENTS_PER_MESSAGE:
        raise AttachmentRejectedError(f"最多 {MAX_ATTACHMENTS_PER_MESSAGE} 个附件")
    rows = list(thread.attachments.filter(pk__in=ids, message__isnull=True))
    if len(rows) != len(set(ids)):
        raise AttachmentRejectedError("附件不存在或已经发送过")
    rows.sort(key=lambda item: ids.index(item.pk))
    return rows


def attach_to_message(rows: list[AIAssistantAttachment], message: AIAssistantMessage) -> None:
    for row in rows:
        row.message = message
        row.save(update_fields=["message"])


def remove_thread_files(thread_id: str) -> None:
    folder = attachment_dir(thread_id)
    if not folder.is_dir():
        return
    try:
        shutil.rmtree(folder)
    except OSError:
        backend_log.warning("assistant attachment dir cleanup failed: %s", folder)


THUMB_SALT = "assistant-attachment-thumb"
THUMB_TTL_S = 3600


def thumb_url(item: AIAssistantAttachment, thread_id: str = "") -> str:
    if not item.thumb:
        return ""
    key = thread_id or item.thread.thread_id
    expires = int(time.time()) // THUMB_TTL_S * THUMB_TTL_S + THUMB_TTL_S
    signature = Signer(salt=THUMB_SALT).sign(f"{key}:{item.pk}:{expires}")
    return f"/api/ai/assistants/threads/{key}/attachments/{item.pk}/thumb/?sig={quote(signature)}"


def find_thread_attachment(
    thread: AIAssistantThread, attachment_id: int
) -> AIAssistantAttachment | None:
    return thread.attachments.filter(pk=attachment_id).first()


def attachment_row(
    item: AIAssistantAttachment, *, inline_thumb: bool = True, thread_id: str = ""
) -> dict:
    return {
        "id": item.pk,
        "name": item.name,
        "kind": item.kind,
        "size": item.size,
        "thumb": item.thumb if inline_thumb else "",
        "thumb_url": thumb_url(item, thread_id),
    }


def build_turn_input(content: str, attachments: list[AIAssistantAttachment]) -> str:
    text = (content or "").strip()
    if not attachments:
        return text
    lines: list[str] = [text or "（见附件）", "", "--- 附件 ---"]
    budget = DOC_CHARS_TOTAL
    for index, item in enumerate(attachments, 1):
        label = f"### 附件{index}：{item.name}（{_size_label(item.size)}）"
        if item.kind == AIAssistantAttachment.KIND_IMAGE:
            lines.append(label)
            lines.append("这是用户上传的图片，当前模型看不到图片内容，不要臆测图中的文字或界面。")
            continue
        lines.append(label)
        body = (item.text or "").strip()
        limit = min(DOC_CHARS_PER_ATTACHMENT, max(budget, 0))
        if limit <= 0:
            lines.append("（本轮附件文本预算已用完，正文未提供，请让用户补充要点）")
            continue
        if len(body) > limit:
            body = body[:limit]
            lines.append(body)
            lines.append("（该文档内容已截断，需要更多请让用户补充要点）")
            budget = 0
        else:
            lines.append(body)
            budget -= len(body)
    return "\n".join(lines)
