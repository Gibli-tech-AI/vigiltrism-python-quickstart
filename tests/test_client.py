from __future__ import annotations

import io
import json
import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import client


class FakeResponse:
    def __init__(self, body: bytes, status: int = 200) -> None:
        self.body = body
        self.status = status

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.body


class ScanPromptTests(unittest.TestCase):
    @patch.dict(os.environ, {"VIGIL_API_KEY": "test-key"})
    @patch("client.urlopen")
    def test_sends_expected_request_and_returns_json(self, mock_urlopen) -> None:
        mock_urlopen.return_value = FakeResponse(b'{"decision":"mock"}')

        result = client.scan_prompt("hello", timeout=3.5)

        self.assertEqual(result, {"decision": "mock"})
        request = mock_urlopen.call_args.args[0]
        self.assertEqual(request.full_url, client.API_URL)
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        self.assertEqual(
            json.loads(request.data.decode("utf-8")),
            {"prompt": "hello"},
        )
        self.assertEqual(mock_urlopen.call_args.kwargs["timeout"], 3.5)

    @patch("client.urlopen")
    def test_requires_api_key(self, mock_urlopen) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "VIGIL_API_KEY"):
                client.scan_prompt("hello")
        mock_urlopen.assert_not_called()

    @patch("client.urlopen")
    def test_rejects_empty_prompt(self, mock_urlopen) -> None:
        with self.assertRaisesRegex(ValueError, "non-empty"):
            client.scan_prompt("   ", api_key="test-key")
        mock_urlopen.assert_not_called()

    @patch("client.urlopen")
    def test_rejects_non_positive_timeout(self, mock_urlopen) -> None:
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            client.scan_prompt("hello", api_key="test-key", timeout=0)
        mock_urlopen.assert_not_called()

    @patch("client.urlopen")
    def test_surfaces_http_error_status_and_body(self, mock_urlopen) -> None:
        mock_urlopen.side_effect = HTTPError(
            client.API_URL,
            401,
            "Unauthorized",
            hdrs=None,
            fp=io.BytesIO(b'{"error":"unauthorized"}'),
        )

        with self.assertRaises(client.VigilAPIError) as caught:
            client.scan_prompt("hello", api_key="test-key")

        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(caught.exception.response, {"error": "unauthorized"})

    @patch("client.urlopen")
    def test_rejects_non_json_success_response(self, mock_urlopen) -> None:
        mock_urlopen.return_value = FakeResponse(b"not-json")

        with self.assertRaisesRegex(ValueError, "non-JSON"):
            client.scan_prompt("hello", api_key="test-key")


if __name__ == "__main__":
    unittest.main()
