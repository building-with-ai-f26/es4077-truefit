"""Your results: a "you are here" map with the downloads, and compact bullets that open in place.

Design: specs/2026-12-01-step-by-step-layout-design.md (The result, PR B).
"""

from tests.browser.test_steps import POSTING, RESUME


def run(page, live_url, fake_api, **kw):
    fake_api(page, **kw)
    page.goto(live_url)
    page.fill("#posting", POSTING)
    page.fill("#master-resume", RESUME)
    page.click("#tailor")
    page.wait_for_selector("#exhibit-1:visible")
    if not kw.get("fail_tailor"):
        page.wait_for_selector("#tailored-resume li")


def test_flagged_bullet_is_served(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    assert page.locator("#tailored-resume .bullet.flagged").count() == 1
