# code-explain-api

Paste a code snippet and get back a plain-language explanation: a
summary, a step-by-step "how it works", a complexity note, and any code
smells spotted along the way — produced by any OpenAI-compatible LLM API
(OpenRouter by default).

Built with FastAPI. The only runtime dependencies are `fastapi` and
`uvicorn`; the LLM call itself uses Python's standard-library `urllib`.

## Run locally

```bash
pip install -r requirements.txt

export LLM_API_KEY=sk-...
export LLM_BASE_URL=https://openrouter.ai/api/v1   # optional, this is the default
export LLM_MODEL=openrouter/free                    # optional, this is the default

uvicorn app:app --port 8000
```

Without `LLM_API_KEY` the service still starts, but `POST /explain`
answers `503` with instructions instead of crashing:

```json
{"error": "LLM_API_KEY is not set. Set the LLM_API_KEY environment variable (and optionally LLM_BASE_URL / LLM_MODEL) and restart the service. Example: LLM_API_KEY=sk-... uvicorn app:app --port 8000"}
```

## Endpoints

| Method | Path       | Description                                  |
| ------ | ---------- | -------------------------------------------- |
| GET    | `/`        | Service info and endpoint list               |
| GET    | `/health`  | Health check → `{"status": "ok", ...}`       |
| POST   | `/explain` | Explain a code snippet                       |

All errors use a consistent shape: `{"error": "..."}`.
CORS is wide open — this is a developer tool.

## Example

```bash
curl -X POST http://localhost:8000/explain \
  -H 'Content-Type: application/json' \
  -d '{"code": "def add(a, b):\n    return a + b", "language": "python"}'
```

Response:

```json
{
  "summary": "Adds two numbers and returns the result.",
  "how_it_works": [
    "Takes parameters a and b",
    "Returns their sum"
  ],
  "complexity": "O(1) time and O(1) space — a single addition.",
  "smells": ["No input validation"],
  "truncated": false
}
```

### Request fields

- `code` (string, required) — the snippet to explain. Snippets longer
  than 12,000 characters are truncated before being sent to the model,
  and the response reports `"truncated": true`.
- `language` (string, optional) — e.g. `python`, `javascript`, `go`;
  helps the model calibrate its explanation.

### Response fields

- `summary` — one or two sentences on what the code does.
- `how_it_works` — the execution steps, in order.
- `complexity` — a short time/space complexity note, with the reason.
- `smells` — code smells, risks, or bad practices spotted; empty when
  none are found.
- `truncated` — whether the input code was cut down to the size limit.

## License

MIT — Yoga (yogaad)
