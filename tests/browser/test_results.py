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


def test_map_shows_counts(page, live_url, fake_api):
    run(page, live_url, fake_api, case="02_normal_product_marketing", flag=1)
    assert "1 to check" in page.inner_text("[data-section=resume]")
    assert "· 2" in page.inner_text("[data-section=gaps]")


def test_map_says_no_gaps(page, live_url, fake_api):
    run(page, live_url, fake_api)  # case 01: no gaps found
    assert "none" in page.inner_text("[data-section=gaps]")
    assert "No gaps found" in page.inner_text("#gap-block")


def test_map_jump_tracks_and_highlights(page, live_url, fake_api, events):
    run(page, live_url, fake_api, case="02_normal_product_marketing")
    page.click("[data-section=gaps]")
    page.wait_for_function("document.querySelector('[data-section=gaps]').getAttribute('aria-current') === 'location'")
    assert ("results_jumped", {"section": "gaps"}) in events(page)


def test_to_check_unfolds_a_folded_job(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    page.click(".entry-toggle >> nth=0")  # fold the job holding the unverified bullet
    assert page.locator(".bullet.flagged").count() == 0
    page.click("[data-section=resume]")
    page.wait_for_selector(".bullet.flagged")
    assert page.locator(".bullet.flagged").is_visible()


def test_panel_copy_button_copies(page, live_url, fake_api):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    run(page, live_url, fake_api)
    page.click("#results-map [data-export=copy]")
    assert page.inner_text("#copy-status").startswith("Copied")


def test_map_lists_only_eligibility_when_tailoring_fails(page, live_url, fake_api):
    run(page, live_url, fake_api, fail_tailor=True)
    page.wait_for_selector("#error:not([hidden])")
    assert page.is_visible("[data-section=eligibility]")
    assert not page.is_visible("[data-section=resume]") and not page.is_visible("[data-section=gaps]")
    assert not page.is_visible("#results-map [data-export=copy]")


def test_recap_line_is_gone(page, live_url, fake_api):
    run(page, live_url, fake_api)
    assert page.locator("text=See the eligibility check").count() == 0
