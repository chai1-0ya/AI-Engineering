from unittest.mock import patch

import pytest

from incident_analysis.analyzer import IncidentAnalysisError, analyze_incident
from incident_analysis.models import IncidentSummary


def test_analyze_incident_with_valid_response():
    """Verify that a valid Gemini response returns an IncidentSummary."""

    mock_response = {
        "response": """
        {
            "severity": "high",
            "symptoms": ["High CPU utilization"],
            "probable_causes": ["Resource-intensive process"],
            "recommended_checks": ["Check running processes"],
            "confidence": 0.85
        }
        """,
        "usage": {},
    }

    with patch(
        "incident_analysis.analyzer.generate_response",
        return_value=mock_response,
    ) as mock_generate:
        result = analyze_incident("Server CPU utilization is above 90%.")

    assert isinstance(result, IncidentSummary)
    assert result.severity == "high"
    assert result.confidence == 0.85
    mock_generate.assert_called_once()


def test_analyze_incident_repairs_invalid_response():
    """Verify that an invalid response is repaired successfully."""

    invalid_response = {
        "response": "{invalid json}",
        "usage": {},
    }

    repaired_response = {
        "response": """
        {
            "severity": "medium",
            "symptoms": ["Disk usage is above 85%"],
            "probable_causes": ["Log files consuming disk space"],
            "recommended_checks": ["Review disk usage and old logs"],
            "confidence": 0.75
        }
        """,
        "usage": {},
    }

    with patch(
        "incident_analysis.analyzer.generate_response",
        side_effect=[invalid_response, repaired_response],
    ) as mock_generate:
        result = analyze_incident("Disk usage is above 85%.")

    assert isinstance(result, IncidentSummary)
    assert result.severity == "medium"
    assert result.confidence == 0.75
    assert mock_generate.call_count == 2


def test_analyze_incident_raises_error_when_repair_fails():
    """Verify controlled error when both responses are invalid."""

    invalid_response = {
        "response": "{invalid json}",
        "usage": {},
    }

    with patch(
        "incident_analysis.analyzer.generate_response",
        side_effect=[invalid_response, invalid_response],
    ) as mock_generate:
        with pytest.raises(IncidentAnalysisError):
            analyze_incident("Server CPU utilization is above 90%.")

    assert mock_generate.call_count == 2
