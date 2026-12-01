"""Layout: steps in a centered group with "What you'll get"; nothing scrolls sideways on a phone."""

from tests.browser.test_steps import tailor


def test_laptop_puts_what_you_get_beside_the_steps(page, live_url):
    page.goto(live_url)
    steps = page.locator("#step-posting").bounding_box()
    get = page.locator("#what-you-get").bounding_box()
    assert steps["width"] <= 720
    assert get["x"] > steps["x"] + steps["width"]  # to the right
    assert abs(get["y"] - steps["y"]) < 40  # level with step 1
    left, right = steps["x"], get["x"] + get["width"]
    assert abs((left + right) - 1280) < 40  # the pair is centered


def test_phone_puts_what_you_get_on_top(page, live_url):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(live_url)
    assert page.locator("#what-you-get").bounding_box()["y"] < page.locator("#step-posting").bounding_box()["y"]


def test_what_you_get_gives_way_to_real_results(page, live_url, fake_api):
    tailor(page, live_url, fake_api)
    assert not page.is_visible("#what-you-get")


def test_phone_has_no_sideways_scroll(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(live_url)
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    tailor(page, live_url, fake_api)
    page.click('[aria-controls="help-copy"]')
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
