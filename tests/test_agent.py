"""Tests for the LLM agent."""

import json
import os
import sys
import pytest
from unittest.mock import patch, MagicMock
from io import StringIO

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent import get_config, call_lllm, main


class TestGetConfig:
    """Tests for the get_config function."""

    def test_reads_environment_variables(self):
        """Test that get_config reads from environment variables."""
        with patch.dict(
            os.environ,
            {
                "LLM_API_KEY": "test-key",
                "LLM_API_BASE": "https://test.api.com/v1",
                "LLM_MODEL": "test-model",
            },
        ):
            config = get_config()
            assert config["api_key"] == "test-key"
            assert config["api_base"] == "https://test.api.com/v1"
            assert config["model"] == "test-model"

    def test_returns_none_for_missing_variables(self):
        """Test that get_config returns None for missing environment variables."""
        with patch.dict(os.environ, {}, clear=True):
            config = get_config()
            assert config["api_key"] is None
            assert config["api_base"] is None
            assert config["model"] is None


class TestCallLlm:
    """Tests for the call_llm function."""

    def test_raises_error_on_missing_config(self):
        """Test that call_llm raises ValueError when config is incomplete."""
        config = {"api_key": None, "api_base": None, "model": None}
        with pytest.raises(ValueError) as excinfo:
            call_lllm("test question", config)
        assert "Missing LLM configuration" in str(excinfo.value)

    def test_raises_error_on_partial_config(self):
        """Test that call_llm raises ValueError when only some config is set."""
        config = {"api_key": "key", "api_base": None, "model": "model"}
        with pytest.raises(ValueError):
            call_lllm("test question", config)

    @patch("agent.urlopen")
    def test_returns_answer_on_success(self, mock_urlopen):
        """Test that call_llm returns the answer from a successful API call."""
        # Mock the API response
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "choices": [{"message": {"content": "Paris is the capital."}}]
        }).encode("utf-8")
        mock_response.__enter__ = lambda self: self
        mock_response.__exit__ = lambda self, *args: None
        mock_urlopen.return_value = mock_response

        config = {
            "api_key": "test-key",
            "api_base": "https://test.api.com/v1",
            "model": "test-model",
        }
        result = call_lllm("What is the capital of France?", config)

        assert "answer" in result
        assert result["answer"] == "Paris is the capital."


class TestMain:
    """Tests for the main CLI entry point."""

    @patch("agent.get_config")
    @patch("agent.call_lllm")
    @patch("sys.argv", ["agent.py", "What", "is", "2+2?"])
    def test_main_outputs_json(self, mock_call_llm, mock_get_config, capsys):
        """Test that main outputs valid JSON."""
        mock_get_config.return_value = {
            "api_key": "key",
            "api_base": "https://api.com",
            "model": "model",
        }
        mock_call_llm.return_value = {"answer": "4"}

        main()
        captured = capsys.readouterr()

        # Verify output is valid JSON
        result = json.loads(captured.out)
        assert result["answer"] == "4"

    @patch("agent.get_config")
    @patch("sys.argv", ["agent.py", "test"])
    def test_main_handles_missing_config(self, mock_get_config, capsys):
        """Test that main handles missing configuration gracefully."""
        mock_get_config.return_value = {
            "api_key": None,
            "api_base": None,
            "model": None,
        }

        with pytest.raises(SystemExit):
            main()

        captured = capsys.readouterr()
        result = json.loads(captured.out)
        assert "error" in result
        assert "Missing LLM configuration" in result["error"]

    @patch("sys.argv", ["agent.py"])
    def test_main_requires_question(self, capsys):
        """Test that main requires a question argument."""
        with pytest.raises(SystemExit):
            main()

        captured = capsys.readouterr()
        result = json.loads(captured.out)
        assert "error" in result
        assert "No question provided" in result["error"]
