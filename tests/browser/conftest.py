"""Headless browser fixtures: the real app on a local port, the API answered from saved results.

Run with `uv run pytest tests/browser` (not part of the default `uv run pytest`). No model calls, no cost.
"""

import json
import os
import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from playwright.sync_api import sync_playwright

RESULTS = Path(__file__).resolve().parents[1] / "eval" / "results" / "build4" / "after-outside-check"

# PostHog isn't loaded without its settings, so a stub records what the page would send.
RECORD_EVENTS = "window.__events = []; window.posthog = { capture: (e, p) => window.__events.push([e, p || {}]) };"


@pytest.fixture(scope="session")
def live_url():
    # Empty, not removed: app.config fills missing variables from .env, which holds the real PostHog project.
    for name in ("POSTHOG_PROJECT_TOKEN", "POSTHOG_HOST"):
        os.environ[name] = ""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config("app.main:app", host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def page(browser):
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    context.add_init_script(RECORD_EVENTS)
    context.route("**/*posthog.com/**", lambda r: r.abort())  # never send test clicks to the real project
    pg = context.new_page()
    pg.set_default_timeout(5000)  # a missing element fails in seconds, not 30
    yield pg
    context.close()


@pytest.fixture
def fake_api():
    def route(page, case: str = "01_normal_tech_pm", flag: int = 0, fail_tailor: bool = False) -> None:
        """Answer the API from a saved case. flag=N marks the first N bullets unverified (no saved case has one);
        fail_tailor answers tailoring with a 503, as when the model is down."""
        saved = json.loads((RESULTS / f"{case}.json").read_text())
        bullets = [b for s in saved["tailor"]["resume"]["sections"] for e in s["entries"] for b in e["bullets"]]
        for bullet in bullets[:flag]:
            bullet.update(status="flagged", included=False, flag_reason="Couldn't find this in your resume.")
        page.route("**/api/start-date", lambda r: r.fulfill(json=saved["start_date"]))
        if fail_tailor:
            page.route("**/api/tailor", lambda r: r.fulfill(
                status=503, json={"error": {"code": "model_unavailable", "message": "Try again."}}))
        else:
            page.route("**/api/tailor", lambda r: r.fulfill(json=saved["tailor"]))
    return route


@pytest.fixture
def events():
    def read(page) -> list[tuple[str, dict]]:
        return [(name, props) for name, props in page.evaluate("window.__events")]
    return read
