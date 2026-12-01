"""Layout: one centered column for the steps; nothing scrolls sideways on a phone."""

from tests.browser.test_steps import tailor


def test_steps_are_one_centered_column(page, live_url):
    page.goto(live_url)
    box = page.locator("#step-posting").bounding_box()
    assert box["width"] <= 720
    assert abs((box["x"] * 2 + box["width"]) - 1280) < 40  # centered in the 1280px window


def test_phone_has_no_sideways_scroll(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    tailor(page, live_url, fake_api)
    page.click('[aria-controls="help-copy"]')
    assert page.evaluate("document.documentElement.scrollWidth") <= 390


def test_upcoming_step_is_faded(page, live_url):
    page.goto(live_url)
    opacity = page.evaluate("getComputedStyle(document.getElementById('step-resume')).opacity")
    assert float(opacity) < 0.6
