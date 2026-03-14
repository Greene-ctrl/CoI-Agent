import pytest
from report_generator import ReportGenerator
import asyncio

class MockLLM:
    async def response_async(self, messages, **kwargs):
        return "# Scientific Report\nThis is a mock report."

@pytest.mark.asyncio
async def test_generate_markdown_report():
    mock_llm = MockLLM()
    report_gen = ReportGenerator(llm=mock_llm)
    result = {
        "idea": {"motivation": "test", "novelty": "test", "method": "test"},
        "experiment": "test experiment",
        "trend": "test trend",
        "future": "test future",
        "entities": ["entity1"]
    }
    report = await report_gen.generate_markdown_report(result, "Test Topic")
    assert "# Scientific Report" in report
    assert "mock report" in report

def test_save_report(tmp_path):
    report_gen = ReportGenerator(llm=MockLLM())
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "test_report.md"
    report_gen.save_report("# Content", str(p))
    assert p.read_text() == "# Content"
