"""Minimal VigilTRiSM Python quickstart client.

This sample deliberately performs one request and does not automatically retry
POST requests. Keep API keys on the server side and load them from the
VIGIL_API_KEY environment variable.
"""
from __future__ import annotations

import argparse
import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API_URL = "https://vigiltrism.ai/api/public/v1/scan"


class VigilAPIError(RuntimeError):
    """Raised when the VigilTRiSM API returns an HTTP error."""

    def __init__(self, status_code: int, response: Any) -> None:
        self.status_code = status_code
        self.response = response
        super().__init__(f"VigilTRiSM API returned HTTP {status_code}: {response}")


def _decode_json(body: bytes) -> Any:
    """Decode a JSON response, preserving non-JSON error bodies for diagnostics."""
    if not body:
        return {}
    try:
        return json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {"raw": body.decode("utf-8", errors="replace")}


def scan_prompt(
    prompt: str,
    *,
    api_key: str | None = None,
    timeout: float = 10.0,
) -> Any:
    """Submit one prompt for scanning and return the API's JSON response.

    Args:
        prompt: Text to submit to the scan endpoint.
        api_key: Optional API key. Defaults to VIGIL_API_KEY.
        timeout: Per-request timeout in seconds.

    Raises:
        ValueError: If the prompt, API key, or timeout is invalid.
        RuntimeError: If the request cannot reach the API.
        VigilAPIError: If the API responds with a non-success HTTP status.
        ValueError: If a successful API response is not valid JSON.
    """
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt must be a non-empty string")

    if timeout <= 0:
        raise ValueError("timeout must be greater than zero")

    token = api_key or os.environ.get("VIGIL_API_KEY")
    if not token:
        raise ValueError("Set VIGIL_API_KEY or pass api_key explicitly")

    payload = json.dumps({"prompt": prompt}, ensure_ascii=False).encode("utf-8")
    request = Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            status_code = response.status
            body = response.read()
    except HTTPError as exc:
        body = exc.read()
        raise VigilAPIError(exc.code, _decode_json(body)) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"Could not reach VigilTRiSM API: {exc}") from exc

    try:
        result = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            f"VigilTRiSM API returned HTTP {status_code} with a non-JSON body"
        ) from exc

    if status_code < 200 or status_code >= 300:
        raise VigilAPIError(status_code, result)

    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Submit a prompt to the VigilTRiSM public scan API."
    )
    parser.add_argument(
        "prompt",
        help="Prompt text to scan. Avoid sending customer secrets or personal data.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        help="Request timeout in seconds (default: 10).",
    )
    args = parser.parse_args()

    try:
        result = scan_prompt(args.prompt, timeout=args.timeout)
    except (ValueError, RuntimeError, VigilAPIError) as exc:
        parser.exit(1, f"Error: {exc}\n")

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
