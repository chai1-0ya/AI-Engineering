import logging
from unittest.mock import Mock, patch

import pytest
import requests

from model_client.client import generate_response


@patch("model_client.client.requests.post")
def test_generate_response_success(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "candidates": [
            {"content": {"parts": [{"text": "Python is a programming language."}]}}
        ]
    }

    mock_post.return_value = mock_response

    with patch.dict(
        "os.environ",
        {
            "GEMINI_API_KEY": "test-api-key",
            "MODEL_NAME": "test-model",
        },
    ):
        result = generate_response("Explain Python.")

    assert result["response"] == "Python is a programming language."
    assert result["usage"] == {}
    mock_post.assert_called_once()


@patch("model_client.client.time.sleep")
@patch("model_client.client.requests.post")
def test_generate_response_retries_after_timeout(mock_post, mock_sleep):
    mock_post.side_effect = requests.exceptions.Timeout

    with patch.dict(
        "os.environ",
        {
            "GEMINI_API_KEY": "test-api-key",
            "MODEL_NAME": "test-model",
        },
    ):
        with pytest.raises(requests.exceptions.Timeout):
            generate_response("Explain Python.")

    assert mock_post.call_count == 3
    assert mock_sleep.call_count == 2
    mock_sleep.assert_any_call(1)
    mock_sleep.assert_any_call(2)


@patch("model_client.client.time.sleep")
@patch("model_client.client.requests.post")
def test_generate_response_does_not_retry_on_403(mock_post, mock_sleep):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "403 Forbidden"
    )

    mock_post.return_value = mock_response

    with patch.dict(
        "os.environ",
        {
            "GEMINI_API_KEY": "invalid-test-key",
            "MODEL_NAME": "test-model",
        },
    ):
        with pytest.raises(requests.exceptions.HTTPError):
            generate_response("Explain Python.")

    mock_post.assert_called_once()
    mock_sleep.assert_not_called()


@patch("model_client.client.requests.post")
def test_generate_response_does_not_log_secrets(mock_post, caplog):
    secret_key = "my-secret-test-api-key"
    sensitive_prompt = "My confidential test prompt."

    mock_response = Mock()
    mock_response.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": "Test response"}]}}]
    }

    mock_post.return_value = mock_response

    caplog.set_level(logging.INFO, logger="model_client.client")

    with patch.dict(
        "os.environ",
        {
            "GEMINI_API_KEY": secret_key,
            "MODEL_NAME": "test-model",
        },
    ):
        result = generate_response(sensitive_prompt)

    assert result["response"] == "Test response"
    assert result["usage"] == {}
    assert secret_key not in caplog.text
    assert sensitive_prompt not in caplog.text
    assert "Sending Gemini API request" in caplog.text
    assert "completed successfully" in caplog.text


@patch("model_client.client.time.sleep")
@patch("model_client.client.requests.post")
def test_generate_response_retries_on_503(mock_post, mock_sleep):
    mock_response = Mock()
    mock_response.status_code = 503

    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "503 Service Unavailable",
        response=mock_response,
    )

    mock_post.return_value = mock_response

    with patch.dict(
        "os.environ",
        {
            "GEMINI_API_KEY": "test-api-key",
            "MODEL_NAME": "test-model",
        },
    ):
        with pytest.raises(requests.exceptions.HTTPError):
            generate_response("Explain Python.")

    assert mock_post.call_count == 3
    assert mock_sleep.call_count == 2
    mock_sleep.assert_any_call(1)
    mock_sleep.assert_any_call(2)
