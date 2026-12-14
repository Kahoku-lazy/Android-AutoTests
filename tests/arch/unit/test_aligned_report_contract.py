import re

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
ALIGNED = ROOT / "engines" / "ae_harness" / "event" / "aligned.py"
MODEL = ROOT / "engines" / "ae_harness" / "event" / "report_model.py"

pytestmark = [pytest.mark.unit, pytest.mark.arch]

SECTIONS = ("run", "input", "replies", "observations", "summary", "events")


class TestAlignedRecordContract:
    def test_schema_version_is_declared(self):
        content = ALIGNED.read_text(encoding="utf-8")
        assert re.search(r'_SCHEMA\s*=\s*"agentscope\.run/1"', content)
        assert '"schema": _SCHEMA' in content

    def test_six_sections_are_emitted(self):
        content = ALIGNED.read_text(encoding="utf-8")
        for section in SECTIONS:
            assert f'"{section}"' in content, f"记录缺 {section} 段"

    def test_folding_goes_through_framework_api(self):
        content = ALIGNED.read_text(encoding="utf-8")
        assert "msg.append_event(" in content
        assert "Msg(" in content

    def test_media_is_kept_as_url_source(self):
        content = ALIGNED.read_text(encoding="utf-8")
        assert "save_media(dump, self.media_dir, as_url=True)" in content

    def test_run_writes_document_and_event_copy(self):
        content = ALIGNED.read_text(encoding="utf-8")
        assert "write_report(build_aligned_report(" in content
        assert '"events"' in content
        assert ".html" not in content


class TestReportDocumentContract:
    def test_schema_and_both_builders_are_declared(self):
        content = MODEL.read_text(encoding="utf-8")
        assert re.search(r'SCHEMA\s*=\s*"agent-report/1"', content)
        assert "def build_run_report(" in content
        assert "def build_aligned_report(" in content

    def test_document_has_five_tab_sources(self):
        content = MODEL.read_text(encoding="utf-8")
        for key in ('"meta"', '"summary"', '"phases"', '"steps"', '"spans"', '"events_digest"'):
            assert key in content, f"文档缺 {key}"

    def test_reply_blocks_are_normalized(self):
        content = MODEL.read_text(encoding="utf-8")
        for block in ('"tool_call"', '"tool_result"', '"thinking"', '"text"', '"hint"'):
            assert block in content, f"缺 {block} 块归一"
        assert '"misc"' in content

    def test_document_never_carries_inline_media(self):
        content = MODEL.read_text(encoding="utf-8")
        assert "data:image" not in content
        assert "file://" not in content
        assert '"key": key' in content or "media" in content

    def test_run_document_lands_on_report_json(self):
        content = MODEL.read_text(encoding="utf-8")
        assert '".report.json"' in content
        assert "def write_run_document(" in content
        assert "def write_report(" in content

    def test_report_path_does_not_render_html(self):
        goal = (ROOT / "engines" / "ae_harness" / "workflow" / "goal.py").read_text(
            encoding="utf-8"
        )
        team = (ROOT / "engines" / "ae_harness" / "workflow" / "team.py").read_text(
            encoding="utf-8"
        )
        bound = (ROOT / "engines" / "backend_bridge" / "workflow" / "bound_sop.py").read_text(
            encoding="utf-8"
        )
        for name, content in (("goal.py", goal), ("team.py", team)):
            assert "HtmlReportRenderer" not in content, f"{name} 的跑完收尾不该再渲染 HTML"
            assert "write_run_document(record" in content, f"{name} 必须写报告文档"
        assert "render_report=False" in bound
        model = MODEL.read_text(encoding="utf-8")
        assert 'with_suffix(".html")' not in model
