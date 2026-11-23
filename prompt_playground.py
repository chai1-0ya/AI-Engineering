import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path

from model_client.client import generate_response

CUSTOMER_FEEDBACK = """
The product quality is good, but delivery was delayed.
Customer support was helpful, although the packaging was damaged.
"""

PROMPT_VARIANTS = {
    "simple": """
    Summarize this customer feedback:

    {feedback}
    """,
    "detailed": """
    You are a customer experience analyst.
    Summarize this feedback and identify the positive
    and negative points.

    Customer feedback:
    {feedback}
    """,
    "structured": """
    Analyze this customer feedback and return the result
    in JSON with three fields:
    positive_points, negative_points, and recommendation.

    Customer feedback:
    {feedback}
    """,
}


OBSERVATIONS = {
    "simple": (
        "Generated a concise summary identifying positive and "
        "negative feedback. No separate recommendations."
    ),
    "detailed": (
        "Generated a detailed analysis with an executive summary, "
        "positive points, negative points, and recommendations."
    ),
    "structured": (
        "Generated the requested three-field JSON structure, "
        "but wrapped the JSON in a Markdown code fence."
    ),
}


def run_experiments():
    results = []

    for experiment_name, prompt_templete in PROMPT_VARIANTS.items():
        prompt = prompt_templete.format(feedback=CUSTOMER_FEEDBACK)

        print(f"\nRunning experiment: {experiment_name}")

        start_time = time.perf_counter()

        api_result = generate_response(prompt)

        end_time = time.perf_counter()

        latency = round(end_time - start_time, 3)

        response = api_result["response"]
        usage = api_result["usage"]

        prompt_tokens = usage.get("promptTokenCount", 0)
        output_tokens = usage.get("candidatesTokenCount", 0)
        total_tokens = usage.get("totalTokenCount", 0)

        results.append(
            {
                "experiment_name": experiment_name,
                "prompt": prompt,
                "response": response,
                "usage": usage,
                "latency_seconds": latency,
                "prompt_tokens": prompt_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens,
                "cost_proxy": total_tokens,
                "observations": OBSERVATIONS[experiment_name],
            }
        )

        print(f"Response received for: {experiment_name}")

    return results


def save_results(results):
    experiment_log = {
        "run_timestamp": datetime.now(UTC).isoformat(),
        "model": os.getenv("MODEL_NAME"),
        "generation_settings": {
            "temperature": "provider default",
            "max_output_tokens": "provider default",
        },
        "experiments": results,
    }

    output_dir = Path("experiments")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "prompt_results.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(experiment_log, file, indent=4)

    print(f"\nExperiment results saved to: {output_file}")


def display_summary(results):
    print("\n" + "=" * 75)
    print("PROMPT EXPERIMENT SUMMARY")
    print("=" * 75)

    for result in results:
        print(f"\nExperiment: {result['experiment_name']}")
        print(f"Latency: {result['latency_seconds']} seconds")
        print(f"Input tokens: {result['prompt_tokens']}")
        print(f"Output tokens: {result['output_tokens']}")
        print(f"Total tokens: {result['total_tokens']}")
        print(f"Cost proxy: {result['cost_proxy']}")

    print("\n" + "=" * 75)


if __name__ == "__main__":
    experiment_results = run_experiments()
    save_results(experiment_results)
    display_summary(experiment_results)
