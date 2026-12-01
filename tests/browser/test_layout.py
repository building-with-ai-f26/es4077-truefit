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


# Results (PR B)
from tests.browser.test_results import run  # noqa: E402


def test_laptop_map_sits_right_of_results(page, live_url, fake_api):
    run(page, live_url, fake_api)
    m, r = page.locator("#results-map").bounding_box(), page.locator("#tailored-resume").bounding_box()
    assert m["x"] > r["x"] + r["width"] and m["width"] <= 280


def test_laptop_map_stays_in_view(page, live_url, fake_api):
    run(page, live_url, fake_api, case="02_normal_product_marketing")
    page.locator("#copy-block").scroll_into_view_if_needed()
    top = page.locator("#results-map").bounding_box()["y"]
    assert 0 <= top <= 40


def test_phone_map_is_a_top_bar(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    run(page, live_url, fake_api)
    page.locator("#gap-block").scroll_into_view_if_needed()
    assert abs(page.locator("#results-map").bounding_box()["y"]) < 2
    assert not page.is_visible("#results-map [data-export=copy]")


def test_phone_jump_lands_below_the_bar(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    run(page, live_url, fake_api, case="02_normal_product_marketing")
    page.click("[data-section=gaps]")
    page.wait_for_timeout(800)
    bar = page.locator("#results-map").bounding_box()
    assert page.locator("#gap-title").bounding_box()["y"] >= bar["y"] + bar["height"] - 1


def test_phone_open_bullet_has_no_sideways_scroll(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    run(page, live_url, fake_api)
    page.locator("#tailored-resume .bullet-toggle").first.click()
    assert page.evaluate("document.documentElement.scrollWidth") <= 390


def test_step_titles_have_no_rule_above(page, live_url):
    # Dec 1 (student): remove the black lines above "The posting" and "About you".
    page.goto(live_url)
    for heading in ["#posting-heading", "#resume-heading"]:
        assert page.evaluate(f"getComputedStyle(document.querySelector('{heading}')).borderTopWidth") == "0px"
