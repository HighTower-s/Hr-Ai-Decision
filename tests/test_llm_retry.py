import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import pytest
from pydantic import SecretStr

import app.main  # noqa: F401  เปิด log เหมือนตอนรัน API จริง
from app.services import llm_service
from app.services.llm_service import LLMError, analyze_resume

CRITERION = {"level": 3, "reason": "เหตุผล", "evidence": [], "missing": []}
ANSWER = {
    **{name: CRITERION for name in ["skills", "knowledge", "experience", "tools"]},
    "education": "ปริญญาตรี วิทยาการคอมพิวเตอร์",
    "strengths": [],
    "gaps": [],
    "summary": "สรุป",
}


@pytest.fixture
def gemini_server(monkeypatch):
    """เซิร์ฟเวอร์ในเครื่องที่ตอบแทน Gemini ตามรหัสใน statuses ทีละครั้ง"""

    class Handler(BaseHTTPRequestHandler):
        statuses = []
        calls = 0

        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            status = Handler.statuses[Handler.calls]
            Handler.calls += 1
            text = json.dumps(ANSWER)
            body = {"candidates": [{"content": {"parts": [{"text": text}]}}]}
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body if status == 200 else {}).encode())

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("GOOGLE_GEMINI_BASE_URL", f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setattr(llm_service.settings, "llm_api_key", SecretStr("test"))
    monkeypatch.setitem(llm_service.RETRY_OPTIONS, "initial_delay", 0)
    monkeypatch.setitem(llm_service.RETRY_OPTIONS, "jitter", 0)
    yield Handler
    server.shutdown()
    server.server_close()


def test_each_retry_is_logged(gemini_server, caplog):
    gemini_server.statuses = [503, 500, 200]

    analyze_resume("resume text")

    retries = [r.getMessage() for r in caplog.records if "Retrying" in r.getMessage()]
    assert len(retries) == 2
    assert "503" in retries[0]
    assert "500" in retries[1]


def test_succeeds_on_third_attempt(gemini_server):
    gemini_server.statuses = [503, 500, 200]

    assert analyze_resume("resume text").summary == "สรุป"
    assert gemini_server.calls == 3


@pytest.mark.parametrize(
    "statuses, expected_calls",
    [([503, 503, 503, 200], 3), ([429, 200], 1), ([400, 200], 1)],
    ids=["gives-up-after-3", "rate-limit-not-retried", "bad-request-not-retried"],
)
def test_request_fails(gemini_server, statuses, expected_calls):
    gemini_server.statuses = statuses

    with pytest.raises(LLMError, match="The LLM request failed"):
        analyze_resume("resume text")
    assert gemini_server.calls == expected_calls
