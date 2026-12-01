# Easier results (PR B) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make "Your results" easy to move through: a "you are here" map with the downloads beside the results (a slim bar on phones), and compact bullets that open their source and Edit/Remove in place when tapped.

**Architecture:** Front end only (`app/static/index.html`, `styles.css`, `app.js`); no API changes. A new `<aside id="results-map">` replaces today's jump bar (`#results-bar`). `renderBullet` renders a closed bullet (text + source tag) and an open bullet (details under it); open state lives on the bullet object so re-renders keep it. The eligibility recap line is dropped, since Exhibit 1 now sits right above the resume.

**Tech Stack:** plain HTML/CSS/JS, pytest, Playwright (`tests/browser`).

**Spec:** `specs/2026-12-01-step-by-step-layout-design.md` ("The result (PR B)" and the Dec 1 revision note: both steps stay open above the results).

## Global Constraints

- Work on branch `results-map`, created from an up-to-date `main`.
- No change to API routes, prompts, truthfulness rules, downloads, saving, Undo, or the Word/PDF/plain-text output.
- No new dependency. DESIGN.md tokens; Three Sizes Rule (36/16/13px for new text); one teal button per step stays true (the map's Copy is the results' one teal button; Word/PDF stay secondary).
- Map sections, in order: `Eligibility` → `#exhibit-1`, `Tailored resume` → `#exhibit-2` resume part (`#tailored-resume`), `Gaps` → `#gap-block`. Counts: resume shows `· N to check` when N unverified bullets exist; gaps shows `· N` or `· none` (gaps none_found still shows today's "No gaps found…" line, FR-017).
- The map panel never changes with what you tap (only the "you are here" highlight and counts change).
- Bullet tap target: the whole bullet row is a `<button class="bullet-toggle" aria-expanded aria-controls="bullet-details-<i>">`; details region holds the flag reason (unverified), sources, Remove/Put back, Edit. Hint above the resume: `Tap a bullet to see where it came from.`
- Source tag text: `L5` style line ids joined with `, ` (`N3` for the student's other writing); unverified bullets show `Unverified` instead.
- New PostHog events, names and simple properties only: `results_jumped` {section: `eligibility`|`resume`|`gaps`}, `bullet_opened` {status: `traced`|`flagged`}. Existing events (`bullet_removed`, `bullet_put_back`, `bullet_edited`, `only_unverified_toggled`, downloads, copy) unchanged.
- Laptop (≥900px): results left (max 980px), map panel 260px right, sticky 16px from top. Phone: map is a sticky bar at the top of the viewport while the results are on screen, section links only; downloads stay in the copy block.
- AGENTS.md: stage files by name, look for " 2" copies, ask before merging.

## Review Focus

1. **Editing a bullet inside an open bullet** expects it to stay open after "Save and re-check" and show the re-checked status, not snap shut. → Task 4 `test_edit_keeps_the_bullet_open`.
2. **"Only unverified" on, then the last unverified bullet is put back/fixed** expects the filter to switch off (today's behavior) and the map count to read correctly. → Task 4 `test_only_unverified_resets_when_none_left` (an edit that re-checks as traced; a put-back bullet stays Unverified by FR-012c).
3. **Jumping to "to check" when the unverified bullet sits in a folded job** expects the job to unfold and the bullet to come into view (today's behavior). → Task 3 `test_to_check_unfolds_a_folded_job`.
4. **Tailoring fails after the check** expects only Eligibility in the results and the map to list only Eligibility. → Task 3 `test_map_lists_only_eligibility_when_tailoring_fails`.
5. **Phone sticky bar** expects a jumped-to heading not to hide under the bar, and no sideways scroll. → Task 5 `test_phone_jump_lands_below_the_bar`, `test_phone_has_no_sideways_scroll` (extend).

---

### Task 1: Test fixture for unverified bullets and gaps

**Files:** Modify `tests/browser/conftest.py`; Test `tests/browser/test_results.py` (new)

**Interfaces:**
- Produces: `fake_api(page, case="01_normal_tech_pm", flag: int = 0, fail_tailor: bool = False)`. `flag=N` marks the first N bullets `status="flagged"`, `included=False`, `flag_reason="Couldn't find this in your resume."` before serving. `fail_tailor` answers `/api/tailor` with 503 `{"error": {"code": "model_unavailable", "message": "Try again."}}`. Default case for gaps: `02_normal_product_marketing` (2 preferred gaps); `01_normal_tech_pm` has none.
- Produces helper in `test_results.py`: `run(page, live_url, fake_api, **kw)` fills posting + resume, clicks `#tailor`, waits for `#exhibit-1` visible and, unless `fail_tailor`, `#tailored-resume li`.

- [ ] **Step 1:** Write `test_flagged_bullet_is_served(page, live_url, fake_api)`: `run(..., flag=1)`; assert `page.locator("#tailored-resume .bullet.flagged").count() == 1`. Run `uv run pytest tests/browser/test_results.py -q` → FAIL (unexpected keyword `flag`).
- [ ] **Step 2:** Implement the parameters (deep-copy the JSON; walk `tailor.resume.sections[].entries[].bullets[]`). Run → PASS; whole browser suite green.
- [ ] **Step 3:** Commit `chore: browser fixture can serve unverified bullets and a failed tailoring`.

### Task 2: Results structure (HTML)

**Files:** Modify `app/static/index.html` (results section); Test `tests/api/test_index_route.py`

**Interfaces — produces ids:** `results-map` (aside, inside `#step-results`, after `results-title`), links `a.map-link[data-section=eligibility|resume|gaps]` with hrefs `#exhibit-1`, `#tailored-resume`, `#gap-block` and child `span.map-count`; `#map-only-unverified` (checkbox, replaces `#only-unverified`); proxy buttons `button[data-export=docx|pdf|copy]`; `p.bullet-hint` before `#tailored-resume`. Removed: `#results-bar` and its children, `#eligibility-recap`.

- [ ] **Step 1: Failing tests**

```python
def test_results_have_a_map_with_downloads(client):
    html = page_html(client)
    assert '<aside id="results-map"' in html
    for section, href in [("eligibility", "#exhibit-1"), ("resume", "#tailored-resume"), ("gaps", "#gap-block")]:
        assert f'data-section="{section}" href="{href}"' in html
    for kind in ["docx", "pdf", "copy"]:
        assert f'data-export="{kind}"' in html
    assert 'id="results-bar"' not in html and 'id="eligibility-recap"' not in html
    assert "Tap a bullet to see where it came from." in html
```

- [ ] **Step 2:** Run → FAIL. **Step 3:** Edit `index.html`; bump `app.js` and `styles.css` `?v=`. **Step 4:** `uv run pytest -q` → PASS (browser suite may fail until Task 3; note it in the ledger).
- [ ] **Step 5:** Commit `feat: results map and bullet hint in the page structure`.

### Task 3: Map behavior (JS)

**Files:** Modify `app/static/app.js` (`updateResultsBar` → `updateMap`; jump handlers; `renderEligibilityRecap` and its call removed; `showResults`/`revealResults` set which links show); Test `tests/browser/test_results.py`

**Interfaces:**
- Produces: `updateMap() -> void` (counts; hides the resume and gaps links until `tailorState` exists; toggles `#map-only-unverified` disabled when no unverified), `nextUnverified() -> void` (today's jump-unverified body, unchanged), and an `IntersectionObserver` that sets `aria-current="location"` on the link whose section is nearest the top.
- Map link click: `preventDefault`, smooth-scroll to the section (the resume link with "to check" calls `nextUnverified()` instead), `track("results_jumped", {section})`.
- `[data-export]` buttons call `.click()` on `#download-docx`, `#download-pdf`, `#copy-resume`.

- [ ] **Step 1: Failing tests** (all in `test_results.py`)

```python
def test_map_shows_counts(page, live_url, fake_api):
    run(page, live_url, fake_api, case="02_normal_product_marketing", flag=1)
    assert "1 to check" in page.inner_text("[data-section=resume]")
    assert "· 2" in page.inner_text("[data-section=gaps]")

def test_map_says_no_gaps(page, live_url, fake_api):
    run(page, live_url, fake_api)  # case 01: none_found
    assert "none" in page.inner_text("[data-section=gaps]")
    assert "No gaps found" in page.inner_text("#gap-block")

def test_map_jump_tracks_and_highlights(page, live_url, fake_api, events):
    run(page, live_url, fake_api, case="02_normal_product_marketing")
    page.click("[data-section=gaps]")
    page.wait_for_function("document.querySelector('[data-section=gaps]').getAttribute('aria-current') === 'location'")
    assert ("results_jumped", {"section": "gaps"}) in events(page)

def test_to_check_unfolds_a_folded_job(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    page.click(".entry-toggle >> nth=0")          # fold the job holding the flagged bullet
    page.click("[data-section=resume]")
    assert page.locator(".bullet.flagged").is_visible()

def test_only_unverified_stays_usable_after_put_back(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    page.check("#map-only-unverified")
    page.click(".bullet.flagged .bullet-toggle"); page.click(".bullet.flagged >> text=Put back")
    # putting it back keeps it Unverified (FR-012c), so the filter stays on and the bullet stays listed
    assert page.locator(".bullet.flagged").count() == 1 and page.is_checked("#map-only-unverified")

def test_panel_copy_button_copies(page, live_url, fake_api):
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    run(page, live_url, fake_api)
    page.click("#results-map [data-export=copy]")
    assert page.inner_text("#copy-status").startswith("Copied")

def test_map_lists_only_eligibility_when_tailoring_fails(page, live_url, fake_api):
    run(page, live_url, fake_api, fail_tailor=True)
    assert page.is_visible("[data-section=eligibility]")
    assert not page.is_visible("[data-section=resume]") and not page.is_visible("[data-section=gaps]")

def test_recap_line_is_gone(page, live_url, fake_api):
    run(page, live_url, fake_api)
    assert page.locator("text=See the eligibility check").count() == 0
```


- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** `uv run pytest tests/browser -q` → PASS. **Step 5:** Commit `feat: results map with counts, jumps, you-are-here and downloads`.

### Task 4: Compact bullets (JS)

**Files:** Modify `app/static/app.js` (`renderBullet`, `startEdit`); Test `tests/browser/test_results.py`

**Interfaces:**
- `renderBullet(bullet, entry)` returns `li.bullet.<status>[.removed][.open]` containing `button.bullet-toggle` (text + `span.source-tag`) and `div.bullet-details` (`hidden` unless `bullet.open`). Toggle flips `bullet.open`, re-renders, and on opening calls `track("bullet_opened", {status})`. Unique `aria-controls` ids per render (`bullet-details-<index>`).
- `startEdit` sets `bullet.open = true` so the re-check result shows in place.

- [ ] **Step 1: Failing tests**

```python
def test_bullets_start_compact(page, live_url, fake_api):
    run(page, live_url, fake_api)
    first = page.locator("#tailored-resume .bullet >> nth=0")
    assert first.locator(".source-tag").inner_text().startswith(("L", "N"))
    assert not first.locator(".bullet-details").is_visible()

def test_tap_opens_source_and_controls_in_place(page, live_url, fake_api, events):
    run(page, live_url, fake_api)
    first = page.locator("#tailored-resume .bullet >> nth=0")
    first.locator(".bullet-toggle").click()
    assert first.locator(".bullet-details").is_visible()
    assert "From your resume" in first.locator(".bullet-details").inner_text()
    assert first.locator("text=Edit").is_visible() and first.locator("text=Remove").is_visible()
    assert ("bullet_opened", {"status": "traced"}) in events(page)

def test_unverified_bullet_is_marked_while_closed(page, live_url, fake_api):
    run(page, live_url, fake_api, flag=1)
    b = page.locator(".bullet.flagged")
    assert b.locator(".source-tag").inner_text() == "Unverified" and not b.locator(".bullet-details").is_visible()

def test_remove_still_works(page, live_url, fake_api):
    run(page, live_url, fake_api)
    first = page.locator("#tailored-resume .bullet >> nth=0")
    first.locator(".bullet-toggle").click(); first.locator("text=Remove").click()
    assert "removed" in page.locator("#tailored-resume .bullet >> nth=0").get_attribute("class")

def test_edit_keeps_the_bullet_open(page, live_url, fake_api):
    page.route("**/api/verify-bullet", lambda r: r.fulfill(json={"status": "traced", "flag_reason": None}))
    run(page, live_url, fake_api)
    first = page.locator("#tailored-resume .bullet >> nth=0")
    first.locator(".bullet-toggle").click(); first.locator("text=Edit").click()
    page.fill(".bullet-edit", "Ran customer discovery with 40+ enterprise customers")
    page.click("text=Save and re-check")
    page.wait_for_selector("#tailored-resume .bullet >> nth=0 >> .bullet-details:visible")
```

(`app.js` `startEdit` reads `check.status` and `check.flag_reason`; add any other field it reads from `tailor.verify_bullet` to the fake.)

```python
def test_only_unverified_resets_when_none_left(page, live_url, fake_api):
    page.route("**/api/verify-bullet", lambda r: r.fulfill(json={"status": "traced", "flag_reason": None}))
    run(page, live_url, fake_api, flag=1)
    page.check("#map-only-unverified")
    b = page.locator(".bullet.flagged")
    b.locator(".bullet-toggle").click(); b.locator("text=Edit").click()
    page.fill(".bullet-edit", "Ran customer discovery with 40+ enterprise customers")
    page.click("text=Save and re-check")
    page.wait_for_function("!document.querySelector('#map-only-unverified').checked")
    assert "to check" not in page.inner_text("[data-section=resume]")
```

- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** `uv run pytest tests/browser -q` and `uv run pytest -q` → PASS. **Step 5:** Commit `feat: compact bullets that open their source and controls in place`.

### Task 5: Layout, phone bar, DESIGN.md

**Files:** Modify `app/static/styles.css`, `DESIGN.md`; Test `tests/browser/test_layout.py`

- Laptop: `#step-results` content in a grid `minmax(0, 980px) 260px`, gap 32px; `#results-map` sticky top 16px: white panel, 1px rule, a 13px teal caps title "On this page", links as rows with a 3px left rule that turns teal and Ground-tinted when `aria-current="location"`, the only-unverified checkbox, then Download PDF / Download Word (secondary) and Copy (primary) stacked.
- Phone (<900px): `#results-map` `position: sticky; top: 0`, one row of section links (horizontal scroll if needed), no title, no buttons; exhibits get `scroll-margin-top` equal to the bar height (48px).
- Bullet: `.bullet-toggle` full-width text button (no border, left aligned, 16px text, focus ring), `.source-tag` 13px teal 600 after the text; `.bullet.open` gets a Ground background; flagged wash kept; `.bullet-hint` 13px Muted.

- [ ] **Step 1: Failing tests**

```python
def test_laptop_map_sits_right_of_results(page, live_url, fake_api):
    run(page, live_url, fake_api)
    m, r = page.locator("#results-map").bounding_box(), page.locator("#tailored-resume").bounding_box()
    assert m["x"] > r["x"] + r["width"] and m["width"] <= 280

def test_phone_map_is_a_top_bar(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    run(page, live_url, fake_api)
    page.locator("#gap-block").scroll_into_view_if_needed()
    assert abs(page.locator("#results-map").bounding_box()["y"]) < 2
    assert not page.is_visible("#results-map [data-export=copy]")

def test_phone_jump_lands_below_the_bar(page, live_url, fake_api):
    page.set_viewport_size({"width": 390, "height": 844})
    run(page, live_url, fake_api, case="02_normal_product_marketing")
    page.click("[data-section=gaps]"); page.wait_for_timeout(700)
    bar = page.locator("#results-map").bounding_box()
    assert page.locator("#gap-title").bounding_box()["y"] >= bar["y"] + bar["height"] - 1
```

Extend `test_phone_has_no_sideways_scroll` to open one bullet before measuring.

- [ ] **Step 2:** Run → FAIL. **Step 3:** CSS; DESIGN.md (Layout: results grid + map; Components: replace the "Exhibit 2 recap" paragraph and the row description with the compact bullet, the map). **Step 4:** Run both suites → PASS. **Step 5:** Screenshots at 1280 and 390 of results with one bullet open; compare with the approved mockup. **Step 6:** Commit `style: results map panel, phone bar, compact bullets`.

### Task 6: Docs and pull request

**Files:** `docs/index.html` (How it works: "bullets with sources and Traced/Unverified badges" → compact bullets that open their sources; decision rows dated Dec 1), `AGENTS.md` (only if a file's role changed)

- [ ] **Step 1:** Decision rows:
  - How do you find your way around the results? A "you are here" list of the three parts (eligibility, tailored resume, gaps) with counts and the downloads, beside the results on a laptop and as a bar on a phone, because it was easy to lose your place and not know what was above or below.
  - Should a side panel show a tapped bullet's details? No: it opens under the bullet, so your eyes don't leave your place and the panel never changes; the panel is only the map and downloads.
  - Track the new actions? Yes: results_jumped and bullet_opened, names only.
- [ ] **Step 2:** `uv run pytest -q`, `uv run pytest tests/browser -q`, `git status` (no " 2" copies).
- [ ] **Step 3:** Final whole-branch review by a fresh reviewer; fix Critical/Important with a failing test first.
- [ ] **Step 4:** Push, open PR (what changed, kept on purpose, events, tests, screenshots). **Stop and ask the student before merging.**
