# LLM Agent Architecture

## Overview

This agent is a CLI tool that calls an LLM (Large Language Model) API and returns the response as JSON. It is designed to be configurable via environment variables, making it easy to switch between different LLM providers.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   CLI Input     │────▶│    agent.py      │────▶│   LLM API       │
│  (question)     │     │  (HTTP client)   │     │  (OpenAI-compat)│
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                │
                                ▼
                        ┌──────────────────┐
                        │  JSON Response   │
                        │  {"answer": "..."}│
                        └──────────────────┘
```

## Components

### `agent.py`

The main entry point containing:

- **`get_config()`**: Reads environment variables for LLM configuration
- **`call_llm(question, config)`**: Makes HTTP POST request to the LLM API
- **`main()`**: CLI entry point that parses arguments and orchestrates the call

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `LLM_API_KEY` | API key for authentication | Yes |
| `LLM_API_BASE` | Base URL of the LLM API (e.g., `https://api.openai.com/v1`) | Yes |
| `LLM_MODEL` | Model name to use (e.g., `gpt-4`, `llama-3`) | Yes |

## API Protocol

The agent uses an OpenAI-compatible chat completions API format:

**Request:**
```json
POST {LLM_API_BASE}/chat/completions
Headers:
  Authorization: Bearer {LLM_API_KEY}
  Content-Type: application/json

Body:
{
  "model": "{LLM_MODEL}",
  "messages": [{"role": "user", "content": "<question>"}],
  "temperature": 0.7
}
```

**Response:**
```json
{
  "answer": "<LLM response text>"
}
```

## Usage

### Basic Usage

```bash
export LLM_API_KEY="your-api-key"
export LLM_API_BASE="https://api.openai.com/v1"
export LLM_MODEL="gpt-4o-mini"

python agent.py "What is the capital of France?"
```

### Output

```json
{
  "answer": "The capital of France is Paris."
}
```

### Error Handling

Missing configuration:
```json
{
  "error": "Missing LLM configuration. Set LLM_API_KEY, LLM_API_BASE, and LLM_MODEL"
}
```

API error:
```json
{
  "error": "API error: 401 Unauthorized"
}
```

## Testing

Run tests with:

```bash
uv run pytest tests/test_agent.py -v
```

## Security Notes

- Never commit `.env` files with real API keys
- Use environment variables or secret management tools
- The agent does not log API keys or sensitive data
