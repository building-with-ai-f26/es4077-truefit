"""Explanations sit behind ? buttons and open in place (student, Dec 1)."""


def test_help_opens_and_closes_in_place(page, live_url, events):
    page.goto(live_url)
    page.click("#next-step")
    btn = page.locator('[aria-controls="help-start-date"]')
    assert not page.is_visible("#help-start-date")
    btn.click()
    assert page.is_visible("#help-start-date") and btn.get_attribute("aria-expanded") == "true"
    assert "Leave blank for June 2027" in page.inner_text("#help-start-date")
    assert ("help_opened", {"field": "start_date"}) in events(page)
    btn.click()
    assert not page.is_visible("#help-start-date") and btn.get_attribute("aria-expanded") == "false"
    assert [e for e in events(page) if e[0] == "help_opened"] == [("help_opened", {"field": "start_date"})]  # closing isn't tracked


def test_help_works_by_keyboard(page, live_url):
    page.goto(live_url)
    page.focus('[aria-controls="help-posting"]')
    page.keyboard.press("Enter")
    assert page.is_visible("#help-posting")


def test_every_help_field_name_is_tracked_with_underscores(page, live_url, events):
    page.goto(live_url)
    page.click("#next-step")
    page.click('[aria-controls="help-master-resume"]')
    assert ("help_opened", {"field": "master_resume"}) in events(page)
