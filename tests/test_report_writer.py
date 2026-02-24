"""Tests for the report writer module."""

import json
from pathlib import Path

from src.report_writer import write_report


def test_write_report(tmp_path, monkeypatch):
    monkeypatch.setattr("src.report_writer.OUTPUT_DIR", tmp_path)

    briefing = "## Test Briefing\n\nThis is a test."
    recommendations = [
        {
            "recommendation": "Buy ETH",
            "reasoning": "Price is low",
            "audience": "Investors",
            "next_step": "Open exchange account",
            "urgency": "medium",
            "category": "Web3",
        }
    ]
    articles_data = [
        {"title": "Test Article", "description": "Desc", "url": "http://test.com", "source": "Test", "published_at": "2025-01-01"}
    ]

    md_path = write_report(briefing, recommendations, articles_data)

    assert md_path.exists()
    content = md_path.read_text()
    assert "Test Briefing" in content
    assert "Buy ETH" in content

    json_files = list(tmp_path.glob("*.json"))
    assert len(json_files) == 1
    data = json.loads(json_files[0].read_text())
    assert len(data["articles"]) == 1
    assert len(data["recommendations"]) == 1


def test_write_report_empty_recommendations(tmp_path, monkeypatch):
    monkeypatch.setattr("src.report_writer.OUTPUT_DIR", tmp_path)

    md_path = write_report("Briefing text", [], [])
    assert md_path.exists()
    content = md_path.read_text()
    assert "Briefing text" in content
