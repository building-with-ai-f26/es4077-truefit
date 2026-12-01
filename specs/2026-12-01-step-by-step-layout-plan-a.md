# Step-by-step first screen (PR A) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the busy first screen with two steps shown one at a time (1 The posting, 2 About you), explanations behind **?** buttons, and results that appear only once they exist.

**Architecture:** Rework `app/static/index.html`, `styles.css` and `app.js` in place; no API or Python changes. Step state lives in `app.js` (`openStep`), explanations become hidden `help` paragraphs toggled by `?` buttons, and Exhibit 1 moves into the results section, hidden until a check returns. PR B (map, compact bullets, dropping the recap line) is a separate plan.

**Tech Stack:** plain HTML/CSS/JS, FastAPI serving `app/static/`, pytest, Playwright (already a dev dependency; Chromium installed).

**Spec:** `specs/2026-12-01-step-by-step-layout-design.md`

## Global Constraints

- Work on branch `step-by-step-first-screen`, created from an up-to-date `main` before Task 1.

- No change to API routes, prompts, truthfulness rules, eligibility logic, downloads, saving or Undo.
- No new dependency or framework. Colors, fonts and DESIGN.md tokens stay; one teal button per step.
- Tabs: `1 Posting` · `2 About you`; after results, an unnumbered `✓ Your results` item.
- Step 2 field label: `When can you start?` (input id `availability` unchanged).
- Next button label: `Next: about you →`. Tailor button label unchanged: `Check eligibility & tailor`.
- Explanations keep today's wording; new Master resume help: `TrueFit only rewords and reorders what's in your resume, and never invents.`
- New PostHog events, names and simple properties only, never posting or resume text: `step_opened` {step: `posting`|`about_you`, via: `next`|`tab`|`edit`|`error`}, `help_opened` {field: `posting`|`start_date`|`master_resume`|`notes`|`button`|`copy`}.
- Next never blocks. Before any result, nothing about the results is shown (no tab, title or empty panel).
- Element IDs used by `app.js` stay where the element still exists.
- AGENTS.md rules: plan before multi-file changes (this plan), stage files by name, check for " 2" copies, ask before merging.

## Review Focus

1. **A returning visitor with a saved profile** expects step 2 already filled, including the start date in its new place, and Undo after "Clear saved" to restore it there. → Task 3 test `test_saved_profile_fills_about_you`.
2. **Pressing the tailor button with no posting** expects step 1 to reopen with the posting box focused and the error showing, not a dead end in step 2. → Task 3 test `test_missing_posting_reopens_step_one`.
3. **A posting link pasted in step 1, then Next** expects the link to be read as today (status row, then text), not lost when step 1 closes. → Task 3 test `test_link_survives_next`.
4. **Editing the posting from the summary line after results** expects the results to stay until the next run, and the summary to update when step 1 closes. → Task 3 test `test_edit_posting_after_results`.
5. **A 390px-wide phone** expects no sideways scrolling (regression of PR #76) and tabs that fit. → Task 5 test `test_phone_has_no_sideways_scroll`.

---

### Task 1: Browser test harness

**Files:**
- Create: `tests/browser/__init__.py`, `tests/browser/conftest.py`, `tests/browser/test_smoke.py`

**Interfaces:**
- Produces fixtures: `live_url -> str` (session: uvicorn serving `app.main:app` on a free port in a background thread, PostHog env vars unset), `page` (Playwright sync Chromium page, 1280×900, with `window.__events = []` and a stub `window.posthog = {capture: (e, p) => window.__events.push([e, p])}` added by `add_init_script`), `fake_api(page, case: str = "01_normal_tech_pm") -> None` (routes `**/api/start-date` to that case's `start_date` JSON and `**/api/tailor` to its `tailor` JSON from `tests/eval/results/build4/after-outside-check/<case>.json`; no model calls), `events(page) -> list[tuple[str, dict]]`.
- `tests/browser` is NOT added to `testpaths`; run with `uv run pytest tests/browser`.

- [ ] **Step 1: Write the smoke test against today's page**

```python
def test_tailor_shows_results(page, live_url, fake_api):
    fake_api(page)
    page.goto(live_url)
    page.fill("#posting", "x" * 200)
    page.fill("#master-resume", "y" * 300)
    page.click("#tailor")
    page.wait_for_selector("#tailored-resume li")
    assert page.is_visible("#copy-block")
```

- [ ] **Step 2: Run it; expect FAIL** (fixtures missing): `uv run pytest tests/browser -q`
- [ ] **Step 3: Write `conftest.py`** with the fixtures above. If the posting check uses a monkeypatched date in API tests, it doesn't matter here: the API is routed.
- [ ] **Step 4: Run; expect PASS:** `uv run pytest tests/browser -q` → `1 passed`. Also `uv run pytest -q` → `349 passed` (browser tests not collected).
- [ ] **Step 5: Commit**

```bash
git add tests/browser/__init__.py tests/browser/conftest.py tests/browser/test_smoke.py
git commit -m "chore: headless browser tests for the page, with the API faked"
```

### Task 2: Page structure (HTML only)

**Files:**
- Modify: `app/static/index.html` (top bar nav, step 1 section, step 2 section, results section)
- Test: `tests/api/test_index_route.py`

**Interfaces:**
- Produces element ids: `step-posting`, `step-resume` (kept; title text `About you`), `posting-summary`, `about-summary` (one-line summaries, `hidden`), `next-step` (Next button), `tab-results` (results tab, `hidden`), `step-results` (now also contains `exhibit-1` above Exhibit 2; whole section `hidden` until a result).
- Help pairs: button `class="help-toggle" aria-expanded="false" aria-controls="help-<field>" data-field="<field>"` with text `?` and `aria-label="About <label>"`, and `<p id="help-<field>" class="help" hidden>` holding today's wording. Fields: `posting`, `start-date`, `master-resume`, `notes`, `button`, `copy` (event property values per Global Constraints: `start_date`, `master_resume` with underscores, via `data-field`).

- [ ] **Step 1: Write failing tests** in `test_index_route.py`

```python
def page(client):
    return client.get("/").text

def test_start_date_lives_in_about_you(client):
    html = page(client)
    about = html.index('id="step-resume"')
    assert html.index('id="availability"') > about
    assert "When can you start?" in html and "About you" in html

def test_every_explanation_is_behind_a_help_button(client):
    html = page(client)
    for field in ["posting", "start-date", "master-resume", "notes", "button", "copy"]:
        assert f'aria-controls="help-{field}"' in html
        assert f'<p id="help-{field}" class="help" hidden>' in html
    assert 'class="hint">Leave blank for June 2027' not in html  # no longer shown under the box

def test_nothing_about_results_before_a_result(client):
    html = page(client)
    assert 'exhibit-table ghost' not in html
    assert '<section id="step-results"' in html and 'id="tab-results"' in html
    assert html.index('id="exhibit-1"') > html.index('id="step-results"')
```

- [ ] **Step 2: Run; expect FAIL:** `uv run pytest tests/api/test_index_route.py -q`
- [ ] **Step 3: Restructure `index.html`:** tabs `1 Posting` (href `#step-posting`), `2 About you` (href `#step-resume`), hidden `#tab-results` `✓ Your results`; step 1 = posting label + help, link/file rows, textarea, sample link, `#next-step`; step 2 = `When can you start?` + help + input, resume, notes, save row, tailor button + help; `#step-results` (`hidden`) holds `#exhibit-1` then today's Exhibit 2 content; copy hint becomes `help-copy`. Delete the ghost table, the empty-state Exhibit 1 copy, the "Next, add your experience…" line, and the `<!-- band -->` wrappers' two-column role. Bump `app.js?v=15` → `v=16` and add the same `?v=16` to `styles.css`.
- [ ] **Step 4: Run; expect PASS:** `uv run pytest -q` → all pass (fix any older assertions on removed wording, don't delete them unless the wording is gone by design).
- [ ] **Step 5: Commit** `git add app/static/index.html tests/api/test_index_route.py` · `feat: two steps and help buttons in the page structure`

### Task 3: Step behavior and the results reveal (JS)

**Files:**
- Modify: `app/static/app.js` (`setStep` at ~155 replaced; `checkAndTailor` ~608; `tailorResume` ~630; `renderStartDate` ~214)
- Test: `tests/browser/test_steps.py`

**Interfaces:**
- Consumes: ids from Task 2; fixtures from Task 1.
- Produces: `openStep(step: "posting" | "about_you", via: "next" | "tab" | "edit" | "error") -> void` (shows that step in full, the other as its summary line when it has content or as a faded title otherwise; sets `aria-current` on its tab; moves focus to the step title; `track("step_opened", {step, via})`); `showResults() -> void` (unhides `#step-results` and `#tab-results`, collapses both steps to summaries, scrolls to results); `summaryText(step) -> string`.

- [ ] **Step 1: Write failing tests**

```python
def test_first_screen_shows_only_step_one(page, live_url):
    page.goto(live_url)
    assert page.is_visible("#posting") and not page.is_visible("#master-resume")
    assert not page.is_visible("#step-results") and not page.is_visible("#tab-results")

def test_next_opens_about_you_and_tracks(page, live_url, events):
    page.goto(live_url); page.click("#next-step")
    assert page.is_visible("#availability") and page.is_visible("#master-resume")
    assert ("step_opened", {"step": "about_you", "via": "next"}) in events(page)

def test_next_never_blocks(page, live_url):
    page.goto(live_url); page.click("#next-step")          # empty posting
    assert page.is_visible("#master-resume")

def test_missing_posting_reopens_step_one(page, live_url, events):
    page.goto(live_url); page.click("#next-step"); page.click("#tailor")
    assert page.is_visible("#error") and page.evaluate("document.activeElement.id") == "posting"
    assert ("step_opened", {"step": "posting", "via": "error"}) in events(page)

def test_results_appear_only_after_tailoring(page, live_url, fake_api):
    fake_api(page); page.goto(live_url)
    page.fill("#posting", "x" * 200); page.click("#next-step")
    page.fill("#master-resume", "y" * 300); page.click("#tailor")
    page.wait_for_selector("#tailored-resume li")
    assert page.is_visible("#exhibit-1") and page.is_visible("#tab-results")
    assert page.is_visible("#posting-summary") and page.is_visible("#about-summary")

def test_edit_posting_after_results(page, live_url, fake_api):
    # run as above, then:
    page.click("#posting-summary >> text=Edit")
    assert page.is_visible("#posting") and page.is_visible("#step-results")

def test_saved_profile_fills_about_you(page, live_url):
    page.goto(live_url)
    page.evaluate("""localStorage.setItem('truefit.v1', JSON.stringify(
        {masterResume: 'R'.repeat(300), availabilityText: 'August 2027', backgroundNotes: '', noteFiles: []}))""")
    page.reload(); page.click("#next-step")
    assert page.input_value("#availability") == "August 2027"
    page.click("#clear-profile"); page.click("#undo-clear")
    assert page.input_value("#availability") == "August 2027"

def test_link_survives_next(page, live_url):
    page.route("**/api/posting-link", lambda r: r.fulfill(json={"text": "Associate PM, Acme. " + "x" * 200, "lines": [], "site": "greenhouse", "host": "boards.greenhouse.io"}))
    page.goto(live_url); page.fill("#posting", "https://boards.greenhouse.io/acme/jobs/1")
    page.click("#next-step"); page.click("text=1 Posting")
    assert page.is_visible("#posting-link-status")
```

(`lines` and `site` follow `read_posting_link` in `app/posting_link.py`; check the real Greenhouse `site` value there.)

- [ ] **Step 2: Run; expect FAIL:** `uv run pytest tests/browser/test_steps.py -q`
- [ ] **Step 3: Implement** `openStep`, `showResults`, `summaryText` in `app.js`; wire `#next-step` (via `next`), tab clicks (`preventDefault`, via `tab`), summary Edit links (via `edit`); in `checkAndTailor` the missing-posting branch calls `openStep("posting", "error")` before focusing; missing-resume branch opens `about_you` the same way; `renderStartDate` unhides `#step-results` with only Exhibit 1 when the check returns; `tailorResume` calls `showResults()` instead of `setStep("step-results")` + `scrollIntoView`. Summary text: step 1 = first non-empty posting line cut to 60 chars (or the link's job name when read); step 2 = `Start: <availability or "June 2027"> · <resume file name or "Pasted resume">`.
- [ ] **Step 4: Run; expect PASS:** `uv run pytest tests/browser -q` and `uv run pytest -q`.
- [ ] **Step 5: Commit** `git add app/static/app.js tests/browser/test_steps.py` · `feat: open one step at a time; results appear only once they exist`

### Task 4: Help buttons (JS)

**Files:**
- Modify: `app/static/app.js` (new small block near the top-level listeners)
- Test: `tests/browser/test_help.py`

**Interfaces:**
- Produces: one delegated click listener on `.help-toggle` that flips `aria-expanded` and the `hidden` of its `aria-controls` target, and on opening calls `track("help_opened", {field})` with `data-field` mapped `start-date`→`start_date`, `master-resume`→`master_resume`.

- [ ] **Step 1: Write failing tests**

```python
def test_help_opens_and_closes_in_place(page, live_url, events):
    page.goto(live_url); page.click("#next-step")
    btn = page.locator('[aria-controls="help-start-date"]')
    btn.click()
    assert page.is_visible("#help-start-date") and btn.get_attribute("aria-expanded") == "true"
    assert "Leave blank for June 2027" in page.inner_text("#help-start-date")
    assert ("help_opened", {"field": "start_date"}) in events(page)
    btn.click()
    assert not page.is_visible("#help-start-date")

def test_help_works_by_keyboard(page, live_url):
    page.goto(live_url)
    page.focus('[aria-controls="help-posting"]'); page.keyboard.press("Enter")
    assert page.is_visible("#help-posting")
```

- [ ] **Step 2: Run; expect FAIL.**  **Step 3: Implement.**  **Step 4: Run; expect PASS** (`uv run pytest tests/browser -q`).
- [ ] **Step 5: Commit** `git add app/static/app.js tests/browser/test_help.py` · `feat: ? buttons open each explanation in place`

### Task 5: Styling and DESIGN.md

**Files:**
- Modify: `app/static/styles.css` (top bar ~63–78, bands ~80–95, narrow screens ~382+), `DESIGN.md` (Layout ~180, Top bar ~197, Exhibit 2 recap note stays for PR B)
- Test: `tests/browser/test_layout.py`

**Interfaces:**
- Classes used by Tasks 2–3: `.step-summary` (one muted line, step title in navy, teal `Edit` link button), `.step-upcoming` (step title at 35% opacity, no body), `.help-toggle` (15px teal-outlined circle, 44px tap target via padding), `.help` (white, 1px teal border, 3px teal left rule, 14px), `#tab-results` (no number; highlighter underline as current). Steps 1–2: one centered column `max-width: 720px`. Results: full width as today (two-column layout arrives in PR B).

- [ ] **Step 1: Write failing tests**

```python
def test_steps_are_one_centered_column(page, live_url):
    page.goto(live_url)
    box = page.locator("#step-posting").bounding_box()
    assert box["width"] <= 720 and abs((box["x"] * 2 + box["width"]) - 1280) < 40

def test_phone_has_no_sideways_scroll(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    fake_api(page); page.goto(live_url)
    # walk: step 1 → step 2 → results (as in Task 3)
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
```

- [ ] **Step 2: Run; expect FAIL.**  **Step 3: Implement the CSS; update DESIGN.md Layout and Top bar to describe two steps + results, help buttons, summaries.**  **Step 4: Run; expect PASS.**
- [ ] **Step 5: Look at it:** screenshot laptop and phone widths of step 1, step 2 with one help open, and results (`page.screenshot(path=<scratchpad>/...)`) and check against the approved mockups.
- [ ] **Step 6: Commit** `git add app/static/styles.css DESIGN.md tests/browser/test_layout.py` · `style: centered steps, summaries, help buttons`

### Task 6: Docs and pull request

**Files:**
- Modify: `docs/index.html` (How it works / After workflow wording for the two steps and ? buttons; decisions table rows dated Dec 1, 2026), `AGENTS.md` (Commands: `uv run pytest tests/browser`; Structure: `tests/browser/`)

- [ ] **Step 1: Update text** that describes the current app (not dated history). Decision rows, in the student's words:
  - Should the first screen show every explanation? No: explanations sit behind a ? next to each box, because the empty first screen felt busy.
  - Where does "Available starting" go? In step 2, "About you", asked as "When can you start?": it's about the student, not the posting.
  - Is the tailored resume a third step? No: the results (eligibility, tailored resume, gaps) appear only after the button, unnumbered.
  - Track the new actions? Yes: step_opened and help_opened (names only), to see whether visitors use the explanations and where they stop.
- [ ] **Step 2: Run everything:** `uv run pytest -q` and `uv run pytest tests/browser -q`; `git status` shows no " 2" copies.
- [ ] **Step 3: Commit, push, open PR** (stage by name). PR body: what changed, kept on purpose (all API, saving, Undo, downloads), new events, test counts, screenshots. **Stop and ask the student before merging.**
