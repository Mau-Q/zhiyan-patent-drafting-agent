from __future__ import annotations

import io
import json
import socket
import unittest
from email.message import Message
from urllib.error import HTTPError, URLError
from unittest.mock import patch

from patent_agent.adapters.qwen import QwenAdapter
from patent_agent.config import QwenConfig
from patent_agent.errors import ModelError


class FakeHttpResponse:
    def __init__(self, payload):
        self._stream = io.BytesIO(json.dumps(payload).encode("utf-8"))
        self.headers = Message()
        self.headers["x-request-id"] = "request-1"

    def read(self):
        return self._stream.read()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class QwenAdapterTests(unittest.TestCase):
    def test_structured_json_request(self):
        cfg = QwenConfig("https://example.invalid/v1", "qwen-test", "secret", "QWEN_API_KEY")
        response = FakeHttpResponse(
            {
                "model": "qwen-test",
                "choices": [{"message": {"content": '{"status":"ok","purpose":"patent_agent_smoke"}'}}],
            }
        )
        with patch("urllib.request.urlopen", return_value=response) as mocked:
            result = QwenAdapter(cfg).smoke_test()
        self.assertEqual(result["status"], "ok")
        request = mocked.call_args.args[0]
        body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(body["response_format"], {"type": "json_object"})
        self.assertIs(body["enable_thinking"], False)
        self.assertEqual(body["temperature"], 0)

    def test_invalid_json_is_rejected(self):
        response = FakeHttpResponse({"choices": [{"message": {"content": "not-json"}}]})
        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaises(ModelError):
                QwenAdapter(QwenConfig("https://example.invalid/v1", "qwen", "secret", "KEY")).complete_json(
                    system_prompt="s", user_prompt="u"
                )

    def test_timeout_and_network_errors_are_sanitized(self):
        cfg = QwenConfig("https://example.invalid/v1", "qwen", "super-secret-key", "KEY", retries=0)
        for error in (socket.timeout(), URLError("network super-secret-key")):
            with self.subTest(error=type(error).__name__), patch("urllib.request.urlopen", side_effect=error):
                with self.assertRaises(ModelError) as caught:
                    QwenAdapter(cfg).complete_json(system_prompt="s", user_prompt="u")
                self.assertNotIn("super-secret-key", str(caught.exception))

    def test_retry_succeeds_and_retry_exhaustion_is_reported(self):
        cfg = QwenConfig("https://example.invalid/v1", "qwen", "secret", "KEY", retries=1)
        response = FakeHttpResponse({"model": "qwen", "choices": [{"message": {"content": '{"ok":true}'}}]})
        with patch("urllib.request.urlopen", side_effect=[URLError("down"), response]) as mocked, patch("time.sleep"):
            result = QwenAdapter(cfg).complete_json(system_prompt="s", user_prompt="u")
        self.assertTrue(result.data["ok"])
        self.assertEqual(mocked.call_count, 2)
        with patch("urllib.request.urlopen", side_effect=URLError("down")), patch("time.sleep"):
            with self.assertRaises(ModelError):
                QwenAdapter(cfg).complete_json(system_prompt="s", user_prompt="u")

    def test_http_error_suppresses_body_and_key(self):
        cfg = QwenConfig("https://example.invalid/v1", "qwen", "api-key-secret", "KEY", retries=0)
        error = HTTPError(cfg.base_url, 401, "api-key-secret", Message(), io.BytesIO(b"api-key-secret"))
        try:
            with patch("urllib.request.urlopen", side_effect=error):
                with self.assertRaises(ModelError) as caught:
                    QwenAdapter(cfg).complete_json(system_prompt="s", user_prompt="u")
        finally:
            error.close()
        self.assertNotIn("api-key-secret", str(caught.exception))

    def test_long_document_timeout_is_forwarded(self):
        cfg = QwenConfig("https://example.invalid/v1", "qwen", "secret", "KEY", timeout_seconds=321)
        response = FakeHttpResponse({"model": "qwen", "choices": [{"message": {"content": '{"ok":true}'}}]})
        with patch("urllib.request.urlopen", return_value=response) as mocked:
            QwenAdapter(cfg).complete_json(system_prompt="s", user_prompt="long")
        self.assertEqual(mocked.call_args.kwargs["timeout"], 321)


if __name__ == "__main__":
    unittest.main()
