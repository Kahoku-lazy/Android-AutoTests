from __future__ import annotations

import uuid

from dataclasses import dataclass
from pathlib import Path

from backend.shared.doc_text import DocumentTextError, extract_document_text

DOCUMENT_EXTENSIONS = {".md", ".markdown", ".docx", ".pdf", ".yaml", ".yml"}
CONFIG_EXTENSIONS = {".yaml", ".yml"}
TASK_ATTACHMENT_MAX_SIZE = 20 * 1024 * 1024
MAX_CASE_DOCUMENTS = 5


class AttachmentError(ValueError):
    pass


def _suffix(filename: str) -> str:
    return Path(str(filename or "")).suffix.lower()


def _safe_name(filename: str) -> str:
    raw = str(filename or "").replace("\\", "/").strip()
    base = Path(raw).name.strip()
    if not base or base in {".", ".."}:
        raise AttachmentError("非法文件名")
    return base


def _check_size(content: bytes) -> None:
    if len(content) > TASK_ATTACHMENT_MAX_SIZE:
        raise AttachmentError("文件过大")


def parse_document_bytes(filename: str, content: bytes) -> tuple[str, str]:
    _check_size(content)
    base = _safe_name(filename)
    ext = _suffix(base)
    if ext not in DOCUMENT_EXTENSIONS:
        raise AttachmentError("文档仅支持 Markdown、Word（.docx）、PDF 与 YAML")
    try:
        text = extract_document_text(base, content)
    except DocumentTextError as exc:
        raise AttachmentError(str(exc)) from exc
    return text, base


def parse_task_attachment_bytes(filename: str, content: bytes) -> tuple[str, str]:
    return parse_document_bytes(filename, content)


@dataclass(frozen=True)
class PreparedUpload:
    kind: str
    filename: str
    body: str
    content: bytes


def _upload_pair(item) -> tuple[str, bytes]:
    if hasattr(item, "read"):
        return _safe_name(getattr(item, "name", "") or "file"), item.read()
    filename, content = item
    return _safe_name(filename), content


def collect_task_files(configs: list, documents: list) -> list[PreparedUpload]:
    if not configs:
        raise AttachmentError("需要一份 YAML 配置")
    if len(configs) != 1:
        raise AttachmentError("只能有一份配置")
    filename, content = _upload_pair(configs[0])
    _check_size(content)
    ext = _suffix(filename)
    if ext not in CONFIG_EXTENSIONS:
        raise AttachmentError("配置只支持 YAML（.yaml / .yml）")
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AttachmentError("YAML 必须是 UTF-8") from exc
    prepared = [PreparedUpload(kind="config", filename=filename, body=text, content=content)]
    for item in documents:
        doc_name, doc_bytes = _upload_pair(item)
        markdown, safe = parse_document_bytes(doc_name, doc_bytes)
        prepared.append(
            PreparedUpload(kind="document", filename=safe, body=markdown, content=doc_bytes)
        )
    return prepared


def store_flat_upload(filename: str, content: bytes) -> str:
    from backend.apps.task_list.upload_cleanup import ensure_upload_dir

    root = ensure_upload_dir()
    target = root / f"{uuid.uuid4().hex}_{_safe_name(filename)}"
    target.write_bytes(content)
    return target.name


def validate_milestone_yaml(text: str) -> None:
    import yaml

    try:
        raw = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise AttachmentError(f"不是合法 YAML：{exc}") from exc
    if isinstance(raw, list):
        raise AttachmentError("需要里程碑格式：顶层是 name 与 steps，不接受用例列表")
    if not isinstance(raw, dict):
        raise AttachmentError("需要里程碑格式：顶层必须是映射")
    if (
        not str(raw.get("name") or "").strip()
        or not isinstance(raw.get("steps"), list)
        or not raw["steps"]
    ):
        raise AttachmentError("需要里程碑格式：顶层要有非空 name 与非空 steps")
    for index, item in enumerate(raw["steps"], 1):
        if not isinstance(item, dict):
            raise AttachmentError(f"第 {index} 步必须是映射")
        if "action" in item or "assert" in item:
            raise AttachmentError(
                "需要里程碑格式：步骤使用 subject 与 description，不接受 action / assert"
            )
        if (
            not str(item.get("subject") or "").strip()
            or not str(item.get("description") or "").strip()
        ):
            raise AttachmentError(f"第 {index} 步缺少 subject 或 description")
        attempts = item.get("max_attempts", 3)
        if not isinstance(attempts, int) or isinstance(attempts, bool) or attempts < 1:
            raise AttachmentError(f"第 {index} 步的 max_attempts 必须是正整数")


def collect_milestone_file(configs: list) -> PreparedUpload:
    if not configs:
        raise AttachmentError("需要一份 YAML 配置")
    if len(configs) != 1:
        raise AttachmentError("只能有一份配置")
    filename, content = _upload_pair(configs[0])
    _check_size(content)
    if _suffix(filename) not in CONFIG_EXTENSIONS:
        raise AttachmentError("配置只支持 YAML（.yaml / .yml）")
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AttachmentError("YAML 必须是 UTF-8") from exc
    validate_milestone_yaml(text)
    return PreparedUpload(kind="config", filename=filename, body=text, content=content)


def collect_document_files(documents: list) -> list[PreparedUpload]:
    if not documents:
        raise AttachmentError("请上传 PRD 或 Word 文档")
    if len(documents) > MAX_CASE_DOCUMENTS:
        raise AttachmentError(f"一次最多上传 {MAX_CASE_DOCUMENTS} 份文档")
    prepared: list[PreparedUpload] = []
    for item in documents:
        doc_name, doc_bytes = _upload_pair(item)
        markdown, safe = parse_document_bytes(doc_name, doc_bytes)
        prepared.append(
            PreparedUpload(kind="document", filename=safe, body=markdown, content=doc_bytes)
        )
    return prepared
