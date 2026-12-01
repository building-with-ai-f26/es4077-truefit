# Step-by-step layout and easier results: design

> **Revised Dec 1, after PR #83 went live:** the student found pressing Next friction for only two steps. Both steps now show at once and stay open above the results; there's no Next button, faded step 2, or summary lines, and the `step_opened` event is removed. Everything else below stands (help buttons, "About you", results not a step, PR B's map and compact bullets). Also added: a "What you'll get" box (three lines: can you apply, a tailored one-page resume, what you're missing) beside the steps on a laptop and above them on a phone, hidden once results arrive, because removing the empty exhibits also hid what the button gives you.

Dec 1, 2026 · Build 5 polish before Demo Day (Dec 8)

## Why

The student finds the app busy. Two problems, in their words:

1. **The empty first screen has a lot of text.** Before anything is pasted, a visitor sees about 300 words: helper sentences under almost every box, the step names twice (tabs and step titles), two empty "Exhibit" panels with "Not checked yet" rows, and repeated reassurance text.
2. **After tailoring, the results are hard to move through:** "losing your place, not knowing what is above/below, and the resume itself taking up a lot of space to where you can't see it all together."

Also: "Available starting" sits in step 1, "The posting", but it's about the student, not the posting.

Demo Day strangers will open the app from a QR code, mostly on phones, so the first screen and the results are what they'll judge.

## Goals

- A calm first screen: one step open at a time, no explanations shown until asked for.
- Every explanation still available, in today's wording, one tap away.
- Results you can move through without losing your place: always know what's above and below, and see most of the resume at once.
- Works on phones as well as laptops.

## Non-goals

- No change to what TrueFit checks or writes: same API routes, prompts, truthfulness rules, eligibility logic, downloads, saving and Undo.
- No new visual identity. Colors, fonts, "The Exhibit" style, and the One Teal Rule (one teal button per step) stay.
- No framework or new dependency (plain HTML/CSS/JS stays).

## Anti-goals (would make it a failure even if it works)

- Hiding TrueFit's trust story (exact quotes, nothing invented) so well that a visitor never learns it.
- An extra click that blocks someone from getting a result (e.g. Next refusing to move on).
- Breaking an existing feature to get the new look: posting links, Word uploads, saved profile, Undo after Clear saved, Leave-site warning, flagged/unverified bullets, Edit and re-check, one-page fit warnings, PostHog events.

## Approaches considered

1. **Rework today's page in place, in two pull requests (chosen).** Same files (`app/static/index.html`, `styles.css`, `app.js`); keep the element IDs the code and tests rely on. PR A = first screen, PR B = results. Each is reviewable and can ship or roll back alone, which also gives the Build 5 rollback check a real case. Schedule: PR A Dec 2, PR B Dec 3, video Dec 4–5.
2. **Rebuild the front end in a framework (React).** Cleaner for a stepped app long term, but adds a dependency (ask-first) and rewrites ~1,000 lines of working code a week before Demo Day. Ruled out.
3. **Ship only the first screen before Demo Day.** Safest, but leaves the results screen, the part people look at longest in a demo, as it is.

The student picked 1.

## What the student decided

Chosen in the browser mockups on Dec 1:

**First screen (PR A)**
- **Two steps, then the result:** 1 The posting → 2 About you → your results. Only the open step is shown in full; step 2 shows as a faded title below step 1.
- **The results are the outcome, not a third step** (student, Dec 1: "I want it to be clear that the tailored resume is the result not another step"; "the result is also the eligibility in addition to the tailored resume and the gaps (if applicable)"). The results are three parts: **Eligibility**, **Tailored resume**, and **Gaps** (what the posting asks for that the resume doesn't show; when there are none, a single line says so). They have no step number, aren't shown or hinted at before the button is pressed, and are titled as the outcome ("Your results"), not as something to do.
- **"Available starting" moves to step 2,** renamed step "About you". The field label becomes "When can you start?". Step 2 holds: When can you start?, Master resume, More about your experience (optional), Save on this device / Clear saved / Undo, and the "Check eligibility & tailor" button.
- **Step 1 is only the posting:** Job posting box (paste or link), Try a sample posting, and a "Next: about you →" button.
- **No explanation text under the boxes.** A small **?** button next to each label opens that box's full explanation in place (pushing content down, not a hover tooltip, so it works on phones). Today's wording is kept.

**The result (PR B)**
- **One scrolling page with a "you are here" map.** A panel beside the results stays in view while scrolling. It lists the parts of the results (Eligibility · Tailored resume · Gaps), highlights the one you're in, shows what needs attention ("1 to check", "2 gaps"), jumps on tap, and holds the Download PDF / Download Word / Copy buttons.
- **The panel never changes with what you tap.** (The student asked whether combining a map with a changing review panel would confuse people; we agreed it would, so the panel is map + downloads only.)
- **Compact resume:** each bullet shows only its text plus a small source tag (e.g. "L5", or "unverified"). Tapping a bullet opens its source quote and its Edit · Remove / Put back links right under it; tapping again closes them. Unverified bullets keep their warm wash so they stand out closed.
- **Phones:** the map becomes a slim bar at the top of the results; bullets open in place the same way.
- **Eligibility moves into the result** as its first section, above the resume. The empty Exhibit 1 panel beside step 1 goes away.

**Tracking**
- **Yes to new PostHog events** (student, Dec 1) for the new actions, with names and simple properties only, never posting or resume text: `step_opened` (step: posting / about_you; via: next / tab / edit), `help_opened` (field: posting / start_date / master_resume / notes / button / copy), `results_jumped` (section: eligibility / resume / gaps), `bullet_opened` (status: traced / unverified). Existing events are unchanged.

## Builder's calls (proposed by Claude; the student can correct)

- **Which explanation goes behind which ?:**
  - Job posting: "Every result shows the exact line it came from, so you can check it in seconds."
  - When can you start?: today's availability hint (Leave blank for June 2027…).
  - Master resume: new short line: TrueFit only rewords and reorders what's in your resume, and never invents.
  - More about your experience: today's notes paragraph (TrueFit uses what you say you did…).
  - Check eligibility & tailor: today's line under the button (Checks the posting… about a minute).
  - Copy-ready resume (in the result): today's copy hint (Plain text for Workday or iCIMS…).
- **Finished steps shrink to one line** with a summary and an **Edit** link: step 1 shows the posting's first line (or the linked job's title), step 2 shows "from June 2027" (or the typed start date) and the resume's file name or "pasted resume".
- **Next never blocks.** With an empty posting it still moves on; the existing "Check eligibility & tailor" error banner asks for the missing posting, with a link back to step 1.
- **Top-bar tabs** become: 1 Posting · 2 About you. Once a result exists, a third item appears with no number, "✓ Your results", styled as an outcome (the highlighter underline) rather than a step. The tabs stay clickable to open a step.
- **The step-2 button stays the one teal button.** "Next: about you →" is teal too, since it's step 1's one action (One Teal Rule holds per step).
- A short hint above the resume: "Tap a bullet to see where it came from."
- Today's sticky jump bar (Unverified, Gaps, Copy & download, Only unverified) is replaced by the map; "Only unverified" moves into the map panel as a toggle.
- The "page scrolls to the results when tailoring ends" behavior stays. Steps 1 and 2 then shrink to one summary line above the result ("Posting: Associate PM, Contoso · Start: June 2027 · Edit"), so the result fills the screen.
- Element IDs used by `app.js` stay the same where the element still exists, to keep the change reviewable.
- **Laptop layout for steps 1–2:** one centered column (about 720px), since the empty exhibit that filled the right side is gone. The result uses the full width: results on the left, the map panel (about 260px) on the right.
- **Eligibility in the result** is today's full Exhibit 1 table (status, quotes, "From your resume" lines). The one-line eligibility recap at the top of Exhibit 2 is dropped, since the table now sits right above the resume; its "See the eligibility check" link goes with it.
- **No gaps found:** the Gaps part shrinks to today's single line ("No gaps found: your own lines back every requirement this posting lists.") and the map shows "Gaps · none". The spec requires saying this explicitly (FR-017), and it's good news worth showing.
- **When the check stops tailoring** ("That doesn't look like a job posting"), the result shows only the Eligibility section, and the map lists only that.
- **Before any result,** nothing about the result is shown: no tab, no faded title, no empty panel.
- **Returning visitors** with a saved profile still start at step 1 (the posting is never saved); step 2 opens already filled.
- **Kept as is:** folding an entry (show/hide a role's bullets), Edit → "Save and re-check", Remove / Put back, struck-through removed bullets, the one-page fit message, the highlighter swipe when results fill.

## What's left to the builder

- Exact spacing, widths and breakpoints, following DESIGN.md (the 900px breakpoint, step title style, colors).
- How the map tracks the current section (e.g. IntersectionObserver).
- Keyboard and screen-reader details: ? buttons use `aria-expanded` and `aria-controls`; step changes move focus to the opened step's title; map links are real links.
- Updating DESIGN.md (layout, top bar tabs, Exhibit sections), the Product Page "How it works" text and a decisions-table row (dated Dec 1, naming the student's reasons above), and AGENTS.md if a file's role changes.

## How it gets checked

- `uv run pytest` (349 today) must pass; `tests/api/test_index_route.py` checks the page and may need updated wording.
- A headless browser check (Playwright, already in the repo's environment) on a local server with the model calls faked: open each step, open each ?, show a saved result, jump with the map, open and close a bullet, at laptop and phone widths. No OpenRouter cost.
- The student checks the live site on their phone after each PR is merged.
