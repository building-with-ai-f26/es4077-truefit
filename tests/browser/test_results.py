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


def first_bullet(page):
    return page.locator("#tailored-resume .bullet").first


def test_bullets_start_compact(page, live_url, fake_api):
    run(page, live_url, fake_api)
    b = first_bullet(page)
    assert b.locator(".source-tag").inner_text().startswith(("L", "N"))
    assert not b.locator(".bullet-details").is_visible()


def test_tap_opens_source_and_controls_in_place(page, live_url, fake_api, events):
    run(page, live_url, fake_api)
    b = first_bullet(page)
    b.locator(".bullet-toggle").click()
    assert b.locator(".bullet-details").is_visible()
    assert "From your resume" in b.locator(".bullet-details").inner_text()
    assert b.locator("text=Edit").is_visible() and b.locator("text=Remove").is_visible()
    assert b.locator(".bullet-toggle").get_attribute("aria-expanded") == "true"
    assert ("bullet_opened", {"status": "traced"}) in events(page)
    b.locator(".bullet-toggle").click()
    assert not b.locator(".bullet-details").is_visible()


def test_unverified_bullet_is_marked_while_closed(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    b = page.locator(".bullet.flagged")
    assert b.locator(".source-tag").inner_text() == "Unverified"
    assert not b.locator(".bullet-details").is_visible()


def test_remove_still_works(page, live_url, fake_api):
    run(page, live_url, fake_api)
    first_bullet(page).locator(".bullet-toggle").click()
    first_bullet(page).locator("text=Remove").click()
    assert "removed" in first_bullet(page).get_attribute("class")


def test_only_unverified_stays_usable_after_put_back(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    page.check("#map-only-unverified")
    page.locator(".bullet.flagged .bullet-toggle").click()
    page.locator(".bullet.flagged >> text=Put back").click()
    # a put-back bullet stays Unverified (FR-012c), so the filter stays on and the bullet stays listed
    assert page.locator(".bullet.flagged").count() == 1 and page.is_checked("#map-only-unverified")


def edit_first(page, text):
    page.route("**/api/verify-bullet", lambda r: r.fulfill(json={"status": "traced", "flag_reason": None, "source_line_ids": ["L5"]}))
    first_bullet(page).locator(".bullet-toggle").click()
    first_bullet(page).locator("text=Edit").click()
    page.fill(".bullet-edit", text)
    page.click("text=Save and re-check")


def test_edit_keeps_the_bullet_open(page, live_url, fake_api):
    run(page, live_url, fake_api)
    edit_first(page, "Ran customer discovery with 40+ enterprise customers")
    page.wait_for_function("document.querySelector('#tailored-resume .bullet .bullet-text').textContent.startsWith('Ran customer discovery')")
    assert first_bullet(page).locator(".bullet-details").is_visible()


def test_only_unverified_resets_when_none_left(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    page.check("#map-only-unverified")
    edit_first(page, "Ran customer discovery with 40+ enterprise customers")
    page.wait_for_function("!document.querySelector('#map-only-unverified').checked")
    assert "to check" not in page.inner_text("[data-section=resume]")


def test_map_says_resume_once_its_heading_is_near_the_top(page, live_url, fake_api):
    run(page, live_url, fake_api, case="02_normal_product_marketing")
    page.evaluate("window.scrollTo(0, document.getElementById('exhibit-2').getBoundingClientRect().top + scrollY - 20)")
    page.wait_for_function("document.querySelector('[data-section=resume]').getAttribute('aria-current') === 'location'")


# Final review fixes (Dec 1)
def test_focus_returns_to_the_bullet_after_save_and_cancel(page, live_url, fake_api):
    run(page, live_url, fake_api)
    edit_first(page, "Ran customer discovery with 40+ enterprise customers")
    page.wait_for_function("document.activeElement.classList.contains('bullet-toggle')")
    first_bullet(page).locator("text=Edit").click()
    page.click("text=Cancel")
    assert page.evaluate("document.activeElement.classList.contains('bullet-toggle')")
    assert "fresh" not in (page.get_attribute("#tailored-resume", "class") or "")


def test_filtered_edit_stays_visible_until_the_filter_changes(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=2)
    page.check("#map-only-unverified")
    edit_first(page, "Ran customer discovery with 40+ enterprise customers")
    page.wait_for_function("document.querySelector('#tailored-resume .bullet-text').textContent.startsWith('Ran customer discovery')")
    assert page.is_checked("#map-only-unverified")
    assert first_bullet(page).locator(".bullet-details").is_visible()


def test_map_download_and_copy_report_in_the_map(page, live_url, fake_api):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    page.route("**/api/resume-pdf", lambda r: r.fulfill(body=b"%PDF-1.4", headers={
        "Content-Type": "application/pdf", "X-Fits-One-Page": "false", "X-Remove-Bullets": "2",
        "Content-Disposition": 'attachment; filename="Resume.pdf"'}))
    run(page, live_url, fake_api)
    page.click("#results-map [data-export=pdf]")
    page.wait_for_function("document.querySelector('#map-status').textContent.includes('runs past one page')")
    page.click("#results-map [data-export=copy]")
    page.wait_for_function("document.querySelector('#map-status').textContent.startsWith('Copied')")


def test_map_copy_keeps_your_place(page, live_url, fake_api):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    run(page, live_url, fake_api)
    page.evaluate("document.getElementById('exhibit-2').scrollIntoView()")
    page.wait_for_timeout(300)
    before = page.evaluate("scrollY")
    page.click("#results-map [data-export=copy]")
    page.wait_for_timeout(300)
    assert abs(page.evaluate("scrollY") - before) < 5


def test_map_jump_moves_keyboard_focus(page, live_url, fake_api):
    run(page, live_url, fake_api, case="02_normal_product_marketing")
    page.click("[data-section=gaps]")
    assert page.evaluate("document.activeElement.id") == "gap-block"
    page.click("[data-section=eligibility]")
    assert page.evaluate("document.activeElement.id") == "exhibit-1"


def test_to_check_jump_focuses_the_bullet(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    page.click("[data-section=resume]")
    assert page.evaluate("document.activeElement.closest('.bullet')?.classList.contains('flagged')")


def test_to_check_counts_only_undecided_bullets(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    assert "1 to check" in page.inner_text("[data-section=resume]")
    page.locator(".bullet.flagged .bullet-toggle").click()
    page.locator(".bullet.flagged >> text=Put back").click()
    assert "to check" not in page.inner_text("[data-section=resume]")
