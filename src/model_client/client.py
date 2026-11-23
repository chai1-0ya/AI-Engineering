import logging
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

MAX_ATTEMPTS = 3
BASE_DELAY = 1

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

logger = logging.getLogger(__name__)


def generate_response(prompt: str) -> dict:
    """Send a prompt to Gemini and return the generated response."""

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("MODEL_NAME")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    if not model_name:
        raise ValueError("MODEL_NAME is not configured.")

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{model_name}:generateContent"
    )

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }

    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    for attempt in range(1, MAX_ATTEMPTS + 1):
        logger.info(
            f"Sending Gemini API request. Attempt {attempt}/{MAX_ATTEMPTS}",
        )
        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=(5, 30),
            )

            response.raise_for_status()

            response_data = response.json()

            generated_text = response_data["candidates"][0]["content"]["parts"][0][
                "text"
            ]

            usage_metadata = response_data.get("usageMetadata", {})

            logger.info("Gemini API request completed successfully.")

            return {
                "response": generated_text,
                "usage": usage_metadata,
            }

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError,
        ):
            logger.warning(
                "Temporary network failure on attempt %s/%s.",
                attempt,
                MAX_ATTEMPTS,
            )

            if attempt == MAX_ATTEMPTS:
                logger.error("Gemini API request failed after all attempts.")
                raise

            delay = BASE_DELAY * (2 ** (attempt - 1))
            logger.warning("Retrying Gemini API request in %s seconds.", delay)
            time.sleep(delay)

        except requests.exceptions.HTTPError as error:
            status_code = (
                error.response.status_code if error.response is not None else None
            )

            if status_code not in RETRYABLE_STATUS_CODES:
                logger.error(
                    "Gemini API request failed with non-retryable HTTP status %s.",
                    status_code,
                )
                raise

            if attempt == MAX_ATTEMPTS:
                logger.error("Gemini API request failed after all attempts.")
                raise

            delay = BASE_DELAY * (2 ** (attempt - 1))
            logger.warning("Retrying Gemini API request in %s seconds.", delay)
            time.sleep(delay)

    raise RuntimeError("Request failed after all retry attempts.")
