from incident_analysis.analyzer import parse_incident_response

raw = """
{
    "severity": "urgent",
    "symptoms": [],
    "probable_causes": ["High workload"],
    "recommended_checks": ["Check running processes"],
    "confidence": 1.5
}
"""

result = parse_incident_response(raw)

print(result.model_dump_json(indent=4))
