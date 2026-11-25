import json

from pydantic import ValidationError

from incident_analysis.models import IncidentSummary
from model_client.client import generate_response


class IncidentAnalysisError(Exception):
    """Raised when incident analysis fails after a repair attempt."""


def build_incident_prompt(incident_description: str) -> str:
    """Build a prompt requesting structured incident analysis."""

    return f"""
You are an experienced infrastructure incident analyst.

Analyze the following incident and return a structured JSON response.

Incident description:
{incident_description}

Your response must contain these five fields:

1. severity: Must be one of "low", "medium", "high", or "critical".
2. symptoms: A list of observed symptoms.
3. probable_causes: A list of possible causes.
4. recommended_checks: A list of checks to investigate the incident.
5. confidence: A numeric value between 0.0 and 1.0.

Rules:
- Return valid JSON only.
- Do not include Markdown code fences.
- Do not add explanations outside the JSON.
- Do not invent observations that are not supported by the incident description.
- Distinguish observed symptoms from possible causes.
- Include all five required fields.
"""


def parse_incident_response(generated_text: str) -> IncidentSummary:
    """Parse JSON text and validate it against the incident schema."""

    data = json.loads(generated_text)

    incident = IncidentSummary.model_validate(data)

    return incident


def analyze_incident(incident_description: str) -> IncidentSummary:
    """Analyze an incident and repair one invalid model response."""

    prompt = build_incident_prompt(incident_description)

    # First attempt
    result = generate_response(prompt)
    generated_text = result["response"]

    try:
        return parse_incident_response(generated_text)

    except (json.JSONDecodeError, ValidationError) as initial_error:
        repair_prompt = f"""
The previous response was invalid.

Return corrected JSON matching this schema:
{json.dumps(IncidentSummary.model_json_schema(), indent=4)}

Original incident:
{incident_description}

Invalid response:
{generated_text}

Validation error:
{initial_error}

Return valid JSON only. Do not include Markdown or explanations.
"""

    # One repair attempt
    repair_result = generate_response(repair_prompt)

    try:
        return parse_incident_response(repair_result["response"])

    except (json.JSONDecodeError, ValidationError) as repair_error:
        raise IncidentAnalysisError(
            "Incident analysis failed even after one repair attempt."
        ) from repair_error
