"""Error messages show where the student is looking, on a phone and on a laptop (Dec 2).

Before, every message went to one box at the top of the page, a screen or more above the button on a phone, so a
refused or failed run looked like nothing happened.
"""

import pytest

from tests.browser.test_results import first_bullet, run
from tests.browser.test_steps import POSTING, RESUME

SIZES = {"phone": {"width": 390, "height": 844}, "laptop": {"width": 1280, "height": 800}}
LIMIT = {"error": {"code": "site_daily_limit", "message": "TrueFit has reached its limit for today. Try again tomorrow."}}

IN_VIEW = """(sel) => { const e = document.querySelector(sel); if (!e || e.hidden || !e.offsetHeight) return false;
  const r = e.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; }"""


def wait_in_view(page, selector):
    page.wait_for_function(IN_VIEW, arg=selector, timeout=3000)  # a smooth scroll may still be moving


@pytest.fixture(params=SIZES)
def sized(request, page):
    page.set_viewport_size(SIZES[request.param])
    return page


def test_empty_posting_message_sits_under_the_posting(sized, live_url):
    sized.goto(live_url)
    sized.click("#tailor")
    wait_in_view(sized, "#error")
    assert sized.evaluate("document.getElementById('posting').nextElementSibling.id") == "error"


def test_daily_limit_shows_under_the_button(sized, live_url):
    sized.route("**/api/start-date", lambda r: r.fulfill(status=429, json=LIMIT))
    sized.goto(live_url)
    sized.fill("#posting", POSTING)
    sized.fill("#master-resume", RESUME)
    sized.click("#tailor")
    wait_in_view(sized, "#error")
    assert "limit for today" in sized.inner_text("#error")
    assert sized.evaluate("document.getElementById('error').previousElementSibling.classList.contains('button-row')")


def test_failed_tailoring_shows_under_the_button(sized, live_url, fake_api):
    run(sized, live_url, fake_api, fail_tailor=True)
    wait_in_view(sized, "#error")
    assert sized.evaluate("document.getElementById('error').previousElementSibling.classList.contains('button-row')")


def test_failed_download_says_so_under_the_buttons(sized, live_url, fake_api):
    run(sized, live_url, fake_api)
    sized.route("**/api/resume-pdf", lambda r: r.fulfill(
        status=429, json={"error": {"code": "rate_limited", "message": "Too many requests. Try again in a minute."}}))
    sized.click("#download-pdf")
    sized.wait_for_function("document.getElementById('copy-status').textContent.startsWith('Too many requests')")
    assert "bad" in sized.get_attribute("#copy-status", "class")
    assert sized.inner_text("#map-status").startswith("Too many requests")  # repeated under the panel's buttons
    assert sized.is_hidden("#error")
    assert sized.is_enabled("#download-pdf")


def test_failed_edit_shows_in_the_editor(sized, live_url, fake_api):
    run(sized, live_url, fake_api)
    sized.route("**/api/verify-bullet", lambda r: r.fulfill(
        status=503, json={"error": {"code": "model_unavailable", "message": "Try again."}}))
    first_bullet(sized).locator(".bullet-toggle").click()
    first_bullet(sized).locator("text=Edit").click()
    sized.fill(".bullet-edit", "Ran customer discovery with 40+ enterprise customers")
    sized.click("text=Save and re-check")
    wait_in_view(sized, "#error")
    assert sized.evaluate("document.getElementById('error').previousElementSibling.classList.contains('bullet-controls')")
