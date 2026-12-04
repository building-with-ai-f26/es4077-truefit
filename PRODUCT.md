# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Second-year NYU Stern MBA students graduating in May 2027 who are recruiting for full-time roles that start in June 2027 or later. They are mid-recruiting, working through many postings, and short on time. Their job: decide quickly whether a role's start date works for them, then send a resume tailored to that posting that gets through applicant tracking systems (Workday, iCIMS) without a single claim they can't back up.

Testers are the builder's classmates in their section, pod, and recruiting clubs, all of whom she can reach directly.

Secondary audience: the course teaching team and the end-of-course sponsor. They read the public Product Page (`docs/index.html`) to evaluate the product, the living PRD, the build log, and the costs.

## Product Purpose

The user pastes one job posting and their master resume. TrueFit then:

1. Checks eligibility: finds the start date and the posting's degree, sponsorship, and years-of-experience requirements, quotes the line each came from, and gives a verdict for the start date (against when the student can start) and the degree (against the degrees on the student's own resume). Sponsorship and years of experience are shown for information.
2. Writes a tailored, ATS-safe resume in which every bullet traces back to the student's own material.
3. Lists the gaps between the posting and the student's experience, grouped as Required and Preferred.
4. Copies the kept bullets as plain text, or downloads them as a one-page Word or PDF file with the same layout (name and contact centered; company and location, then title and dates, left and right aligned).

It replaces the current routine: reading every posting closely for a buried or vague start date, tailoring by hand or with ChatGPT, re-checking every line because the AI invents skills and metrics, then fixing scrambled fields in Workday or iCIMS.

Success means classmates use TrueFit instead of that mix, and say it is faster and that they no longer re-check every line. The PRD's targets are:

- under 30 seconds to a start-date verdict, and under 2 minutes to a copy-ready resume
- at least 9 of 10 start-date verdicts matching a human reviewer, and never a date the posting doesn't state
- 100% of copy-ready bullets traced, with zero altered numbers
- at least 9 of 10 clean pastes into Workday or iCIMS
- at least 3 testers who say it is faster

## Positioning

"100% true" is the claim a general-purpose AI tool can't truthfully make. Inside TrueFit, the model only finds, quotes, and drafts. Plain Python code decides verdicts and verifies claims. It confirms that every quote appears word for word in the posting, checks every bullet against the numbered resume lines it cites (numbers must match exactly, and skill words that appear only in the posting are rejected), and runs a second model support check. Anything that can't be traced is flagged and left out by default. Every fact is shown next to its source text, so the user can check it in seconds.

## Operating Context

- Students paste text: a posting copied from a job board (or a link to it, read from Greenhouse, Lever, Ashby, Workday, or a page's JobPosting data; LinkedIn, Indeed, and login-only boards are pasted), plus a master resume and optionally other writing about their own experience (notes, past cover letters, STAR stories, application essays). The resume and the other writing can also come from Word (.docx) files; PDFs are pasted. Only statements of what they did count; goals and plans never support a claim.
- Availability is an "available starting" month (default June 2027, and any later start fits), ASAP, or Flexible.
- The finished output is pasted into Workday or iCIMS application forms.
- The product is built for the NYU Stern course "Building with AI" (Fall 2026). Weekly builds are due at noon New York time, there is a 2-minute demo, and a sponsor memo is due Dec 14, 2026. The app has been live since Nov 18, 2026 at https://es4077-truefit.onrender.com (Render's free plan); Build 5 is due Dec 7 and Demo Day is Dec 8, 2026.
- The public Product Page doubles as the living PRD and weekly build log, served by GitHub Pages from `main` → `/docs`.

## Capabilities and Constraints

**Start-date check**

- Verdicts use fixed categories: In window, Likely in window (vague), Partly in window, Flexible / to discuss, Outside window, Likely too early.
- TrueFit never guesses a date. When a posting gives no date, it assumes the role starts as soon as possible and says so: "Likely too early" for a student available later, with a prompt to ask the recruiter.
- A graduation window counts as quoted evidence, with a note saying the verdict is based on it.
- Postings aimed at undergraduates or bachelor's-only new-grad programs show the Degree row as Unclear, with the quoted line (this replaced an earlier warning on Nov 13).

**Eligibility**

- Runs in the same model call as the start-date check. Python confirms every quote appears word for word in the posting.
- Degree gets a verdict (Meets, Doesn't meet, Unclear, Not stated) from the degrees on the student's own Education lines (J.D., MBA, master's, bachelor's, PhD, M.D.), quoting the resume line it used; a degree the posting prefers is shown but never changes the verdict. A posting aimed at undergraduates is Unclear, with the quoted line.
- Sponsorship and years of experience are information only: the row names what the posting says ("No sponsorship", "4+ years required") with the quote. The Sponsorship row appears only when the posting mentions sponsorship or work authorization. TrueFit never asks students about visas or their work history.
- One verdict per requirement, no overall pass/fail. The action title counts only start date and degree.

**Tailored resume**

- Each bullet shows its text and a small tag for its source line (or "Unverified"); tapping it shows the line it came from and Remove / Edit.
- Students can remove, restore, or edit bullets, and edits are re-checked.
- The resume is copied in one action.

**Output format**

- Output is plain, single-column text with standard headings and hyphen bullets only: no tables, columns, icons, or decorative formatting.

**Gap list**

- Gaps are grouped Required and Preferred, and unlabeled requirements count as Required. Each gap quotes the posting and may carry a short note on how serious it is (a required license is often a dealbreaker; a tool is usually learnable) and the closest related line from the student's own writing. Soft skills and eligibility items are never gaps. Gaps from the same posting bullet show as one row with that bullet quoted, and the gap list sits above the copy-ready text so students see it before copying. When a years line names a kind of experience ("6+ years in B2B product management"), the years stay in eligibility and the kind of experience is checked as a gap. Related industry experience fills an industry gap (billing work at a bank counts as fintech); credentials, tools, and named skills must be named in the student's lines. Built in Build 3 (Nov 17).

**Privacy**

- There are no accounts and nothing is stored on a server.
- The master resume is saved only on the student's device and can be cleared at any time.
- Analytics (PostHog) never include posting or resume text.

**Out of scope**

- Scraping job boards, auto-applying, or auto-filling forms
- Application tracking
- Cover letters, LinkedIn rewrites, and interview prep
- Designed templates or PDF styling
- PDF upload (Word files can be uploaded since Nov 18), reading postings from LinkedIn, Indeed, or pages behind a login, non-English postings, and accounts or syncing across devices

**Stack**

- Python 3.12, FastAPI and Uvicorn, a plain HTML/CSS/JS frontend in `app/static/`, OpenRouter (Claude Sonnet 5.5), uv, and pytest.
- The Product Page is a single static `docs/index.html`.

**Open product questions**

- How often the fact check flags fair rewordings
- How the Word download does in an iCIMS application (Workday tested once on Dec 4: contact, jobs and dates filled in; no description box for jobs, so bullets weren't collected; one of two schools didn't match Workday's school list)

## Brand Commitments

- **Name:** TrueFit.
- **Pitch line (binding):** "Paste a job posting. Know if you're eligible, starting with the start date, and get a resume for it that's ATS-ready and 100% true."
- **Voice:** plain language, with short literal sentences and no hype. Verdicts and errors are explained in one plain sentence each.
- **Course framing:** the Product Page must show the NYU Stern "Building with AI" (Fall 2026) context, the living PRD, and the weekly build log, including real progress, failures, costs, and hours.

## Evidence on Hand

As of Dec 3, 2026:

- **Live app:** https://es4077-truefit.onrender.com since Nov 18, 2026, with a `/health` address checked every 5 minutes by UptimeRobot (Dec 1) and a tested rollback in Render (Dec 1: old version live in about 15 seconds).
- **Evals against the real model:** 31-case start-date and eligibility eval (Nov 13): 31 of 31 start dates and 27 of 27 requirement rows, no invented dates or requirements. 16-case tailoring eval (Nov 18): 0 truthfulness violations, 24 of 24 expected gaps found and grouped. Build 4 output-quality scorecard, 10 cases × 4 rules: 38/40 before fixes, 40/40 after (Nov 24), still 40/40 after the Nov 28 changes.
- **Automated tests:** 362 passing (`uv run pytest`), plus 61 browser tests (`uv run pytest tests/browser`).
- **Costs:** about $0.025 per full run (eligibility check and tailoring). $6.36 of OpenRouter credit used of a $12 lifetime account budget (Dec 3); the live site's own key has used $0.38. Cumulative build spend $46.50 (credits bought plus two months of Claude Pro); hosting, uptime checks, PostHog, and the Product Page are free.
- **Usage (PostHog, live site, through Dec 2):** 60 page views from 15 visitors, 7 eligibility checks, 3 tailored resumes, 4 Word/PDF downloads. 4 people besides the builder used it: 3 end to end (two at class testing on Nov 24, one outside tester on Nov 28) and 1 eligibility check only.
- **Outside feedback:** the Nov 24 tester said everything worked (and hit a refused Word upload, since fixed); the Nov 28 tester said the bullets were good and accurate to his experience and raised three problems, all fixed the same day.
- **Screenshots and video:** `docs/images/app-build5-eligibility.png`, `app-build5-tailored.png`, `app-build5-phone.png`; the 2-minute demo video (Dec 3) is at the top of the Product Showcase, hosted on Google Drive.
- The detailed spec is in `specs/001-start-date-truthful-resume/`.

Not yet available: a human review of 10+ real postings, 10 Workday/iCIMS tests (1 Workday upload so far, Dec 4; no iCIMS), and testers saying it's faster (to ask at Demo Day). Future work must not invent any of these.

## Product Principles

1. **Truth over polish.** No claim, date, or number appears that the user's own material or the posting doesn't contain. Untraced content stays out by default.
2. **Show the source.** Every extracted fact sits next to the exact text it came from, so it can be checked in seconds. When something isn't stated, the product says "Not stated."
3. **One core workflow.** Posting and resume go in; verdict, tailored resume, and gaps come out. Anything beyond that requires a PRD update first.
4. **Plain output that survives ATS parsers.** Copy-ready text pastes cleanly into Workday and iCIMS; the Word download uses one column, a standard font, and no tables, text boxes, or Word header/footer.
5. **Simple and explainable.** The builder must be able to defend every component at Demo Day and in the sponsor memo.

## Accessibility & Inclusion

The target is WCAG 2.2 AA for both the app and the Product Page. That covers contrast, full keyboard operation, visible focus, labelled form fields, and verdicts and badges that don't rely on color alone.
