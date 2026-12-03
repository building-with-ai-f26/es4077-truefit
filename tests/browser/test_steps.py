"""Both steps show at once; the results appear below them only once they exist.

Design: specs/2026-12-01-step-by-step-layout-design.md (revised Dec 1: with only two steps, pressing Next was friction).
"""

POSTING = "Associate Product Manager, Contoso. Start date: June 2027. " + "x" * 200
RESUME = "Priya Raman\nEXPERIENCE\n" + "y" * 300


def tailor(page, live_url, fake_api):
    fake_api(page)
    page.goto(live_url)
    page.fill("#posting", POSTING)
    page.fill("#master-resume", RESUME)
    page.click("#tailor")
    page.wait_for_selector("#tailored-resume li")


def test_both_steps_show_from_the_start(page, live_url):
    page.goto(live_url)
    assert page.is_visible("#posting") and page.is_visible("#availability") and page.is_visible("#master-resume")
    assert not page.is_visible("#step-results") and not page.is_visible("#tab-results")
    assert page.locator("#next-step").count() == 0


def test_tabs_jump_to_a_step(page, live_url):
    page.goto(live_url)
    page.click(".steps a[href='#step-resume']")
    page.wait_for_function("location.hash === '#step-resume'")
    assert page.is_visible("#master-resume")


def test_missing_posting_focuses_the_posting(page, live_url):
    page.goto(live_url)
    page.fill("#master-resume", RESUME)
    page.click("#tailor")
    assert page.is_visible("#error")
    assert page.evaluate("document.activeElement.id") == "posting"


def test_results_appear_below_both_steps(page, live_url, fake_api, events):
    tailor(page, live_url, fake_api)
    assert page.is_visible("#exhibit-1") and page.is_visible("#exhibit-2") and page.is_visible("#tab-results")
    assert page.is_visible("#posting") and page.is_visible("#master-resume")  # the steps stay open above
    assert not [e for e in events(page) if e[0] == "step_opened"]  # nothing opens or closes any more


def test_saved_profile_fills_about_you(page, live_url):
    page.goto(live_url)
    page.evaluate("""localStorage.setItem('truefit.v1', JSON.stringify(
        {masterResume: 'R'.repeat(300), availabilityText: 'August 2027', backgroundNotes: '', noteFiles: [], savedAt: Date.now()}))""")
    page.reload()
    assert page.input_value("#availability") == "August 2027"
    page.click("#clear-profile")
    page.click("#undo-clear")
    assert page.input_value("#availability") == "August 2027"


def test_unreadable_link_shows_its_message_and_focuses_the_posting(page, live_url):
    page.route("**/api/posting-link", lambda r: r.fulfill(status=422, json={
        "error": {"code": "blocked", "message": "This site doesn't let TrueFit read its postings."}}))
    page.goto(live_url)
    page.fill("#posting", "https://www.linkedin.com/jobs/view/1")
    page.fill("#master-resume", RESUME)
    page.click("#tailor")
    page.wait_for_selector("#posting-link-error:not([hidden])")
    assert page.evaluate("document.activeElement.id") == "posting"


def test_focus_moves_to_results(page, live_url, fake_api):
    tailor(page, live_url, fake_api)
    assert page.evaluate("document.activeElement.id") == "results-title"


def test_failed_rerun_hides_the_old_resume(page, live_url, fake_api):
    tailor(page, live_url, fake_api)
    page.fill("#posting", "Senior Analyst, Fabrikam. " + "z" * 200)
    page.unroute("**/api/tailor")
    page.route("**/api/tailor", lambda r: r.fulfill(status=503, json={"error": {"code": "model_unavailable", "message": "Try again."}}))
    page.click("#tailor")
    page.wait_for_selector("#error:not([hidden])")
    assert not page.is_visible("#exhibit-2")
    assert page.evaluate("document.activeElement.id") == "tailor"


def test_sample_resume_fills_the_resume_box(page, live_url, events):
    page.goto(live_url)
    page.click("#sample-resume")
    text = page.input_value("#master-resume")
    assert text.startswith("Jordan Lee") and "Fabrikam Advisory" in text
    assert page.evaluate("document.activeElement.id") == "master-resume"
    assert ("sample_resume_used", {}) in [(n, {}) for n, _ in events(page)]


def test_sample_resume_and_posting_run_end_to_end(page, live_url, fake_api):
    fake_api(page)
    page.goto(live_url)
    page.click("#sample-posting")
    page.click("#sample-resume")
    page.click("#tailor")
    page.wait_for_selector("#tailored-resume li")


def test_sample_resume_alone_does_not_warn_before_leaving(page, live_url):
    page.goto(live_url)
    page.click("#sample-resume")
    assert page.evaluate("hasUnsavedWork()") is False
