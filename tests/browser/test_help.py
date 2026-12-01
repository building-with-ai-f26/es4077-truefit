"""Explanations sit behind ? buttons and open in place (student, Dec 1)."""


def test_help_opens_and_closes_in_place(page, live_url, events):
    page.goto(live_url)
    btn = page.locator('[aria-controls="help-start-date"]')
    assert not page.is_visible("#help-start-date")
    btn.click()
    assert page.is_visible("#help-start-date") and btn.get_attribute("aria-expanded") == "true"
    assert "Leave blank for June 2027" in page.inner_text("#help-start-date")
    assert ("help_opened", {"field": "start_date", "via": "click"}) in events(page)
    btn.click()
    assert not page.is_visible("#help-start-date") and btn.get_attribute("aria-expanded") == "false"
    assert [e for e in events(page) if e[0] == "help_opened"] == [("help_opened", {"field": "start_date", "via": "click"})]  # closing isn't tracked


def test_help_works_by_keyboard(page, live_url):
    page.goto(live_url)
    page.focus('[aria-controls="help-posting"]')
    page.keyboard.press("Enter")
    assert page.is_visible("#help-posting")


def test_every_help_field_name_is_tracked_with_underscores(page, live_url, events):
    page.goto(live_url)
    page.click('[aria-controls="help-master-resume"]')
    assert ("help_opened", {"field": "master_resume", "via": "click"}) in events(page)


def test_hover_shows_the_explanation_on_desktop(page, live_url, events):
    page.goto(live_url)
    page.hover('[aria-controls="help-start-date"]')
    page.wait_for_selector("#help-start-date:not([hidden])")
    page.mouse.move(5, 5)
    page.wait_for_selector("#help-start-date[hidden]", state="attached")
    assert ("help_opened", {"field": "start_date", "via": "hover"}) in events(page)


def test_click_while_hovering_keeps_it_open(page, live_url):
    page.goto(live_url)
    btn = page.locator('[aria-controls="help-start-date"]')
    btn.hover()
    page.wait_for_selector("#help-start-date:not([hidden])")
    btn.click()
    page.mouse.move(5, 5)
    page.wait_for_timeout(300)
    assert page.is_visible("#help-start-date") and btn.get_attribute("aria-expanded") == "true"
