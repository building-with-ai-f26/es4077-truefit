def test_index_fills_posthog_settings(client, monkeypatch):
    monkeypatch.setenv("POSTHOG_PROJECT_TOKEN", "phc_test")
    monkeypatch.setenv("POSTHOG_HOST", "https://us.i.posthog.com")
    page = client.get("/").text
    assert '<meta name="posthog-token" content="phc_test" />' in page
    assert '<meta name="posthog-host" content="https://us.i.posthog.com" />' in page


def test_index_leaves_posthog_empty_when_unset(client, monkeypatch):
    monkeypatch.delenv("POSTHOG_PROJECT_TOKEN", raising=False)
    monkeypatch.delenv("POSTHOG_HOST", raising=False)
    page = client.get("/").text
    assert '<meta name="posthog-token" content="" />' in page
    assert "{{" not in page


def test_static_files_are_revalidated(client):
    r = client.get("/static/app.js")
    assert r.status_code == 200
    assert r.headers["cache-control"] == "no-cache"


def test_replays_never_record_words(client):
    # The page shows students' resumes and postings; replays must mask all text, not only the boxes.
    js = client.get("/static/posthog.js").text
    assert "maskTextSelector: '*'" in js
    assert "maskAllInputs: true" in js
    assert "mask_all_text: true" in js


# Step-by-step layout (Dec 1): two steps, explanations behind ? buttons, nothing about results before a result.
def page_html(client):
    return client.get("/").text


def test_start_date_lives_in_about_you(client):
    html = page_html(client)
    assert html.index('id="availability"') > html.index('id="step-resume"')
    assert "When can you start?" in html and "About you" in html


def test_every_explanation_is_behind_a_help_button(client):
    html = page_html(client)
    for field in ["posting", "start-date", "master-resume", "notes", "button", "copy"]:
        assert f'aria-controls="help-{field}"' in html
        assert f'<p id="help-{field}" class="help" hidden>' in html
    assert 'class="hint">Leave blank for June 2027' not in html  # no longer shown under the box


def test_nothing_about_results_before_a_result(client):
    html = page_html(client)
    assert "exhibit-table ghost" not in html
    assert '<section id="step-results" class="results" aria-labelledby="results-title" hidden>' in html
    assert 'id="tab-results"' in html
    assert html.index('id="exhibit-1"') > html.index('id="step-results"')


def test_no_next_button_or_step_summaries(client):
    # Dec 1 (revised): both steps show at once, so there's nothing to open, close or summarize.
    html = page_html(client)
    assert 'id="next-step"' not in html and 'class="step-summary"' not in html


def test_page_says_what_you_will_get(client):
    # Dec 1: without the empty exhibits, a visitor couldn't see what pressing the button gives them.
    html = page_html(client)
    assert '<aside id="what-you-get"' in html
    for line in ["Can you apply?", "A tailored one-page resume", "What you're missing"]:
        assert line in html
    assert html.index('id="what-you-get"') < html.index('id="step-posting"')  # first on a phone


def test_results_have_a_map_with_downloads(client):
    # Dec 1: it was easy to lose your place in the results and not know what was above or below.
    html = page_html(client)
    assert '<aside id="results-map"' in html
    for section, href in [("eligibility", "#exhibit-1"), ("resume", "#tailored-resume"), ("gaps", "#gap-block")]:
        assert f'data-section="{section}" href="{href}"' in html
    for kind in ["docx", "pdf", "copy"]:
        assert f'data-export="{kind}"' in html
    assert 'id="results-bar"' not in html and 'id="eligibility-recap"' not in html
    assert "Tap a bullet to see where it came from." in html


def test_resume_and_notes_boxes_say_upload_type_or_paste(client):
    # Dec 1 (student): the boxes should say you can upload, type, or paste.
    html = page_html(client)
    for box in ['id="master-resume"', 'id="background-notes"']:
        tag = html[html.index(box):html.index(">", html.index(box))]
        for word in ["Paste", "type", "upload"]:
            assert word.lower() in tag.lower(), (box, word)


def test_sample_posting_is_a_demo_posting(client):
    # Dec 1 (student, for demos): a buried start date with two dates, a required degree, a fuller gap list,
    # and nothing that goes out of date (the old sample's application deadline was Dec 1, 2026).
    js = client.get("/static/app.js").text
    sample = js[js.index("const SAMPLE_POSTING = `"):js.index("`;", js.index("const SAMPLE_POSTING = `"))]
    first_line = sample.split("`", 1)[1].splitlines()[0]
    assert "2027" not in first_line  # the start date isn't in the title
    assert "August 3, 2027" in sample and "February 2027" in sample
    assert "MBA required" in sample
    assert "Nice to have" in sample and "close" not in sample.lower()
