from __future__ import annotations

import tempfile

from pathlib import Path

from utils.logs import backend_log

PLAIN_TEXT_SUFFIXES = {".md", ".markdown", ".txt", ".yaml", ".yml", ".json", ".csv"}


class DocumentTextError(ValueError):
    pass


def _suffix(filename: str) -> str:
    return Path(str(filename or "")).suffix.lower()


def _fallback_docx(path: str) -> str:
    from docx import Document

    document = Document(path)
    parts: list[str] = []
    for para in document.paragraphs:
        text = (para.text or "").strip()
        if not text:
            continue
        style = str(getattr(getattr(para, "style", None), "name", "") or "").lower()
        if style.startswith("heading"):
            digits = "".join(ch for ch in style if ch.isdigit())
            level = min(int(digits or 1), 6)
            parts.append(f"{'#' * level} {text}")
        else:
            parts.append(text)
    for table in document.tables:
        rows = [
            [(cell.text or "").strip().replace("\n", " ") for cell in row.cells]
            for row in table.rows
        ]
        rows = [row for row in rows if any(row)]
        if not rows:
            continue
        width = max(len(row) for row in rows)
        for row in rows:
            row.extend([""] * (width - len(row)))
        parts.append("| " + " | ".join(rows[0]) + " |")
        parts.append("|" + "---|" * width)
        for row in rows[1:]:
            parts.append("| " + " | ".join(row) + " |")
    return "\n\n".join(parts).strip()


def _fallback_pdf(path: str) -> str:
    import fitz

    document = fitz.open(path)
    parts: list[str] = []
    for page in document:
        text = (page.get_text() or "").strip()
        if text:
            parts.append(f"--- Page {page.number + 1} ---\n{text}")
    return "\n\n".join(parts).strip()


def _fallback_convert(path: str) -> str:
    ext = _suffix(Path(path).name)
    if ext == ".docx":
        return _fallback_docx(path)
    if ext == ".pdf":
        return _fallback_pdf(path)
    return ""


def convert_with_markitdown(path: str) -> str:
    from markitdown import MarkItDown

    markitdown_error: Exception | None = None
    try:
        result = MarkItDown().convert(path)
        text = str(getattr(result, "text_content", "") or "").strip()
        if text:
            return text
    except Exception as exc:
        markitdown_error = exc
        backend_log.warning("MarkItDown 解析失败，改用本地兜底: %s: %s", type(exc).__name__, exc)

    try:
        fallback = _fallback_convert(path)
    except Exception as exc:
        backend_log.exception("本地文档解析失败: %s", path)
        raise DocumentTextError(f"文档解析失败: {exc}") from exc
    if fallback:
        return fallback
    if markitdown_error is not None:
        raise DocumentTextError(f"文档解析失败: {markitdown_error}") from markitdown_error
    raise DocumentTextError("文档解析失败: 没有可用文本")


def extract_document_text(filename: str, content: bytes) -> str:
    ext = _suffix(Path(str(filename or "")).name)
    if ext in PLAIN_TEXT_SUFFIXES:
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise DocumentTextError("文档必须是 UTF-8 编码") from exc
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(content)
        tmp_path = tmp.name
    try:
        return convert_with_markitdown(tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)
