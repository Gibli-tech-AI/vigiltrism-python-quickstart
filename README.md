# VigilTRiSM Python Quickstart

A minimal Python example for calling the VigilTRiSM public scan endpoint.

> This repository contains an integration example only. It does not contain
> VigilTRiSM production source code. The example uses the request shape that
> was already present in this repository: a JSON object with a `prompt` field.
> The server response is printed as returned; this sample does not assume an
> undocumented response schema.

## Requirements

- Python 3.10 or newer
- A VigilTRiSM API key
- No third-party Python packages are required

## 1. Set your API key

Linux / macOS:

```bash
export VIGIL_API_KEY="YOUR_API_KEY"
```

PowerShell:

```powershell
$env:VIGIL_API_KEY = "YOUR_API_KEY"
```

Do not commit API keys, paste them into source files, or expose secret keys in
browser-side code. Use this example from a trusted server or local development
environment.

## 2. Run a scan

```bash
python client.py "Summarize the data-retention policy in this sample text."
```

The client sends:

- `POST https://vigiltrism.ai/api/public/v1/scan`
- `Authorization: Bearer <VIGIL_API_KEY>`
- `Content-Type: application/json`
- JSON body: `{"prompt": "..."}`

The result is printed as JSON. HTTP errors, connection failures, invalid input,
and non-JSON success responses are surfaced as errors. The client uses a
10-second request timeout by default and deliberately does not retry a POST
request automatically.

## 3. Use the function in your application

```python
from client import scan_prompt

result = scan_prompt("Text to inspect before an agent acts.")
print(result)
```

Pass `api_key="..."` only from secure server-side configuration. Otherwise,
the function reads `VIGIL_API_KEY` from the environment.

## 4. Run the local tests

```bash
python -m unittest discover -s tests -v
```

The tests mock HTTP responses; they do not call the live API.

## Integration safety

- Run the scan before an agent performs a consequential action.
- Treat API failures as an unresolved security decision; do not silently proceed
  with a protected action when the required check did not complete.
- Apply authorization and action validation in trusted application code too.
- Avoid sending secrets, credentials, customer records, or unnecessary personal
  data in test prompts.
- Confirm endpoint behavior and current API-key provisioning with the VigilTRiSM
  project owner before using this sample in production.
