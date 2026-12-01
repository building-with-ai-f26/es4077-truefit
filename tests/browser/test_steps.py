"""Two steps, one open at a time; the results appear only once they exist (design: specs/2026-12-01-step-by-step-layout-design.md)."""

POSTING = "Associate Product Manager, Contoso. Start date: June 2027. " + "x" * 200
RESUME = "Priya Raman\nEXPERIENCE\n" + "y" * 300


def tailor(page, live_url, fake_api):
    fake_api(page)
    page.goto(live_url)
    page.fill("#posting", POSTING)
    page.click("#next-step")
    page.fill("#master-resume", RESUME)
    page.click("#tailor")
    page.wait_for_selector("#tailored-resume li")


def test_first_screen_shows_only_step_one(page, live_url):
    page.goto(live_url)
    assert page.is_visible("#posting") and not page.is_visible("#master-resume")
    assert not page.is_visible("#step-results") and not page.is_visible("#tab-results")


def test_next_opens_about_you_and_tracks(page, live_url, events):
    page.goto(live_url)
    page.fill("#posting", POSTING)
    page.click("#next-step")
    assert page.is_visible("#availability") and page.is_visible("#master-resume")
    assert not page.is_visible("#posting")
    assert page.is_visible("#posting-summary") and "Associate Product Manager" in page.inner_text("#posting-summary")
    assert page.evaluate("document.activeElement.id") == "resume-heading"
    assert ("step_opened", {"step": "about_you", "via": "next"}) in events(page)


def test_next_never_blocks(page, live_url):
    page.goto(live_url)
    page.click("#next-step")  # empty posting
    assert page.is_visible("#master-resume")


def test_tab_opens_a_step(page, live_url, events):
    page.goto(live_url)
    page.click(".steps a[data-step=about_you]")
    assert page.is_visible("#master-resume")
    assert page.get_attribute(".steps a[data-step=about_you]", "aria-current") == "step"
    page.click(".steps a[data-step=posting]")
    assert page.is_visible("#posting")
    assert ("step_opened", {"step": "posting", "via": "tab"}) in events(page)


def test_missing_posting_reopens_step_one(page, live_url, events):
    page.goto(live_url)
    page.click("#next-step")
    page.fill("#master-resume", RESUME)
    page.click("#tailor")
    assert page.is_visible("#error") and page.is_visible("#posting")
    assert page.evaluate("document.activeElement.id") == "posting"
    assert ("step_opened", {"step": "posting", "via": "error"}) in events(page)


def test_results_appear_only_after_tailoring(page, live_url, fake_api):
    tailor(page, live_url, fake_api)
    assert page.is_visible("#exhibit-1") and page.is_visible("#exhibit-2") and page.is_visible("#tab-results")
    assert page.is_visible("#posting-summary") and page.is_visible("#about-summary")
    assert not page.is_visible("#posting") and not page.is_visible("#master-resume")
    assert "Start: June 2027" in page.inner_text("#about-summary")


def test_edit_posting_after_results(page, live_url, fake_api, events):
    tailor(page, live_url, fake_api)
    page.click("#posting-summary >> text=Edit")
    assert page.is_visible("#posting") and page.is_visible("#step-results")
    assert ("step_opened", {"step": "posting", "via": "edit"}) in events(page)


def test_saved_profile_fills_about_you(page, live_url):
    page.goto(live_url)
    page.evaluate("""localStorage.setItem('truefit.v1', JSON.stringify(
        {masterResume: 'R'.repeat(300), availabilityText: 'August 2027', backgroundNotes: '', noteFiles: [], savedAt: Date.now()}))""")
    page.reload()
    assert page.is_visible("#posting")  # still starts at the posting, which is never saved
    page.click("#next-step")
    assert page.input_value("#availability") == "August 2027"
    page.click("#clear-profile")
    page.click("#undo-clear")
    assert page.input_value("#availability") == "August 2027"


def test_link_survives_next(page, live_url):
    page.route("**/api/posting-link", lambda r: r.fulfill(json={
        "text": POSTING, "lines": 12, "site": "greenhouse", "host": "boards.greenhouse.io"}))
    page.goto(live_url)
    page.fill("#posting", "https://boards.greenhouse.io/acme/jobs/1")
    page.click("#next-step")
    page.click(".steps a[data-step=posting]")
    page.wait_for_selector("#posting-link-status:not([hidden])")
    assert "Read from boards.greenhouse.io" in page.inner_text("#posting-link-status")


# Final review fixes (Dec 1)
def test_unreadable_link_reopens_step_one(page, live_url, events):
    page.route("**/api/posting-link", lambda r: r.fulfill(status=422, json={
        "error": {"code": "blocked", "message": "This site doesn't let TrueFit read its postings."}}))
    page.goto(live_url)
    page.fill("#posting", "https://www.linkedin.com/jobs/view/1")
    page.click("#next-step")
    page.fill("#master-resume", RESUME)
    page.click("#tailor")
    page.wait_for_selector("#posting-link-error:not([hidden])")
    assert page.is_visible("#posting") and page.is_visible("#posting-link-error")
    assert ("step_opened", {"step": "posting", "via": "error"}) in events(page)


def test_focus_moves_to_results(page, live_url, fake_api):
    tailor(page, live_url, fake_api)
    assert page.evaluate("document.activeElement.id") == "results-title"


def test_summary_shows_the_job_once_the_link_is_read(page, live_url):
    page.route("**/api/posting-link", lambda r: r.fulfill(json={
        "text": POSTING, "lines": 12, "site": "greenhouse", "host": "boards.greenhouse.io"}))
    page.goto(live_url)
    page.fill("#posting", "https://boards.greenhouse.io/acme/jobs/1")
    page.click("#next-step")
    page.wait_for_function("document.querySelector('#posting-summary').innerText.includes('Associate Product Manager')")


def test_failed_rerun_hides_the_old_resume(page, live_url, fake_api):
    tailor(page, live_url, fake_api)
    page.click("#posting-summary >> text=Edit")
    page.fill("#posting", "Senior Analyst, Fabrikam. " + "z" * 200)
    page.click("#next-step")
    page.unroute("**/api/tailor")
    page.route("**/api/tailor", lambda r: r.fulfill(status=503, json={"error": {"code": "model_unavailable", "message": "Try again."}}))
    page.click("#tailor")
    page.wait_for_selector("#error:not([hidden])")
    assert not page.is_visible("#exhibit-2")
    assert page.evaluate("document.activeElement.id") == "tailor"
