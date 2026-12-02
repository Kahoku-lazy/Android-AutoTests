from __future__ import annotations

import logging
import re

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import frontmatter

from engines.backend_bridge.agents.skill_tools import domain_presets

__all__ = ["SkillSpec", "list_skills", "skill_root"]

logger = logging.getLogger(__name__)

_CATEGORY_ORDER = ("platform", "admin", "general")
_NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")


@dataclass(frozen=True)
class SkillSpec:
    name: str
    description: str
    dir: str
    category: str
    tools: tuple[dict, ...] = field(default_factory=tuple)


def skill_root() -> Path:
    return Path(__file__).resolve().parent


def _parse_tools(raw: Any) -> tuple[tuple[dict, ...] | None, str]:
    if raw is None:
        return (), ""
    if not isinstance(raw, list):
        return None, "tools 必须是数组"
    presets = domain_presets()
    parsed: list[dict] = []
    for item in raw:
        if not isinstance(item, dict):
            return None, "tools 每项必须是对象"
        domain = str(item.get("domain") or "").strip()
        preset = str(item.get("preset") or "all").strip()
        if domain not in presets:
            return None, f"未知工具域：{domain}"
        if preset not in presets[domain]:
            return None, f"工具域 {domain} 没有预设 {preset}"
        parsed.append({"domain": domain, "preset": preset})
    return tuple(parsed), ""


def _load_skill(md: Path, category: str) -> SkillSpec | None:
    try:
        doc = frontmatter.loads(md.read_text(encoding="utf-8-sig"))
    except Exception as exc:  # noqa: BLE001 - 单个技能读失败不影响其它技能
        logger.warning("读取技能失败 %s: %s", md, exc)
        return None
    name = str(doc.get("name") or "").strip()
    description = str(doc.get("description") or "").strip()
    if not name or not description:
        logger.warning("技能缺少 name 或 description：%s", md)
        return None
    if not _NAME.match(name):
        logger.warning("技能名不是 kebab-case：%s（%s）", name, md)
        return None
    tools, reason = _parse_tools(doc.get("tools"))
    if tools is None:
        logger.warning("技能 %s 的 tools 不合法：%s", name, reason)
        return None
    return SkillSpec(
        name=name,
        description=description,
        dir=str(md.parent),
        category=category,
        tools=tools,
    )


def list_skills(*, include_admin: bool = False, root: Path | None = None) -> list[SkillSpec]:
    base = root or skill_root()
    found: dict[str, SkillSpec] = {}
    for category in _CATEGORY_ORDER:
        if category == "admin" and not include_admin:
            continue
        folder = base / category
        if not folder.is_dir():
            continue
        for skill_dir in sorted(item for item in folder.iterdir() if item.is_dir()):
            md = skill_dir / "SKILL.md"
            if not md.is_file():
                continue
            spec = _load_skill(md, category)
            if spec is None:
                continue
            if spec.name in found:
                logger.warning("技能名重复，保留 %s，忽略 %s", found[spec.name].dir, spec.dir)
                continue
            found[spec.name] = spec
    return list(found.values())
