"""The page end to end in a headless browser, with the API answered from saved Build 4 results (no model cost)."""


def test_tailor_shows_results(page, live_url, fake_api):
    fake_api(page)
    page.goto(live_url)
    page.fill("#posting", "x" * 200)
    page.click("#next-step")
    page.fill("#master-resume", "y" * 300)
    page.click("#tailor")
    page.wait_for_selector("#tailored-resume li")
    assert page.is_visible("#copy-block")


def test_test_runs_never_load_real_posthog(page, live_url):
    page.goto(live_url)
    assert page.get_attribute('meta[name="posthog-token"]', "content") == ""
