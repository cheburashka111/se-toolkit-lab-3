#!/usr/bin/env python3
"""CLI agent that calls an LLM and returns a JSON response.

Usage:
    python agent.py "Your question here"

Environment variables:
    LLM_API_KEY: API key for the LLM service
    LLM_API_BASE: Base URL of the LLM API
    LLM_MODEL: Model name to use
"""

import json
import os
import sys
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def get_config():
    """Read LLM configuration from environment variables."""
    return {
        "api_key": os.environ.get("LLM_API_KEY"),
        "api_base": os.environ.get("LLM_API_BASE"),
        "model": os.environ.get("LLM_MODEL"),
    }


def call_lllm(question: str, config: dict) -> dict:
    """Call the LLM API and return the response.
    
    Args:
        question: The question to ask the LLM
        config: Configuration dict with api_key, api_base, model
        
    Returns:
        dict with 'answer' key containing the LLM response
        
    Raises:
        ValueError: If configuration is missing
        RuntimeError: If API call fails
    """
    if not all([config["api_key"], config["api_base"], config["model"]]):
        raise ValueError(
            "Missing LLM configuration. Set LLM_API_KEY, LLM_API_BASE, and LLM_MODEL"
        )
    
    # Build the API endpoint URL
    url = f"{config['api_base'].rstrip('/')}/chat/completions"
    
    # Build the request payload (OpenAI-compatible format)
    payload = {
        "model": config["model"],
        "messages": [
            {"role": "user", "content": question}
        ],
        "temperature": 0.7,
    }
    
    # Create the HTTP request
    data = json.dumps(payload).encode("utf-8")
    req = Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config['api_key']}",
        },
        method="POST",
    )
    
    try:
        with urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
            answer = result["choices"][0]["message"]["content"]
            return {"answer": answer}
    except HTTPError as e:
        raise RuntimeError(f"API error: {e.code} {e.reason}") from e
    except URLError as e:
        raise RuntimeError(f"Failed to connect to LLM API: {e.reason}") from e


def main():
    """Main entry point for the CLI agent."""
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No question provided. Usage: agent.py <question>"}))
        sys.exit(1)
    
    question = " ".join(sys.argv[1:])
    
    try:
        config = get_config()
        result = call_lllm(question, config)
        print(json.dumps(result, indent=2))
    except ValueError as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)
    except RuntimeError as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)


if __name__ == "__main__":
    main()
