# Sponsor Memo — Invest, Maintain, or Sunset

**Due:** Monday, Dec 14, 2026 at noon, New York time  
**Product:** TrueFit ([Live app](https://es4077-truefit.onrender.com) · [Product Page](https://building-with-ai-f26.github.io/es4077-truefit/))  
**Builder:** Emma Schmidt

---

## 1. Executive Call: `MAINTAIN`
Keep TrueFit running and refocus it on the one thing no other app did: telling you whether you qualify (start date, years of experience, degree). It costs almost nothing to keep ($0 hosting, ~2.5¢ a run, a hard $12 cap) and it works (40/40 on my scorecard). But real use is too thin to invest more: 4 outside users ran it, and on Demo Day 2 new visitors opened it and neither started.

---

## 2. Real Usage & Evidence

- **Users & sessions (PostHog):** Through Dec 2: 15 visitors and 60 page views on the live site, with 7 eligibility checks, 3 tailored resumes, and 4 Word/PDF downloads. Four people besides me used it: three ran it end to end (two in class testing on Nov 24, one outside tester on Nov 28) and one only checked eligibility. **Demo Day (Dec 8):** 2 new visitors, both on phones; one stayed about 2 minutes and tapped once, the other left after one view. Neither started a check (no check or tailoring events in PostHog that day).
- **What worked in their hands:** Three of four outside users went from posting to tailored resume without help. What sets TrueFit apart, compared with the other resume apps shown on Demo Day: (1) it is the only one that checks eligibility before tailoring, and (2) it lets you review and edit the resume in the app, seeing where each bullet came from, instead of going straight to a download or a text box to copy.
- **Where they got stuck or what broke:** An outside reviewer's Word resume was refused as too large (Nov 24), and a tester who wasn't an MBA student showed the degree check assumed an MBA (Nov 28). Both fixed. On Demo Day the presentation was a slide only, and TrueFit was the last of several resume apps, near the end of 50+ presentations. My read: it blended in, and the eligibility check was not what people saw first. A QR code on a slide was not enough to get people to try it, and on a phone most people have no posting or resume at hand.

---

## 3. Total Cost of Ownership (TCO) & Unit Economics
*As of Dec 8, 2026.*

| Cost Category | Actual Spend | Notes |
| :--- | :--- | :--- |
| **Coding Agent / Build Tokens** | $34.00 | Claude Pro, two months prorated from the annual plan |
| **Runtime Inference / API Calls** | $6.54 | OpenRouter (Claude Sonnet 5.5), including about $1.80 of test and scorecard runs. Avg **~$0.025 per completed task** (eligibility check + tailored resume + gap list). Spending capped at $12 |
| **Hosting & Infrastructure** | $0 / month | Render (free plan), UptimeRobot, PostHog, and GitHub Pages are all free. The cost: a 30–60 s wake-up after a quiet spell |
| **Builder Hours** | 37 hrs | 4 + 7 + 8 + 5 + 10 across Builds 1–5, plus 3 for Demo Day and this memo |
| **Total Sprint Cost** | **$40.54 + 37 hrs** | $46.50 cash out, including $5.96 of credit still unused |

At ~2.5¢ a run, a heavy recruiting season (say 20 applications a student) costs about 50¢ per student in AI calls. The main cost of TrueFit is my time, not money.

---

## 4. What Broke (and How You Recovered)

- **Ran out of money on launch day.** On Nov 18 the first $5 of credit ran out and a live check failed. I added limits: 10 AI requests a minute and 50 a day per visitor, 200 a day for the whole site, and a hard spending cap with auto top-up off. On Dec 3 I found the live site used a different key, still on its old, lower limit, and raised it before Demo Day.
- **The visitor limit didn't work at first.** A live test of 30 calls let 25 through, because the app read the visitor's address from the wrong header. After the fix, calls 11–30 are refused.
- **Model output.** On the Build 4 scorecard, one AI reply was unreadable on all three tries, and two resumes were true but didn't read as tailored. Fixed and re-scored on the same 10 cases: 38/40 → 40/40. Still not fully consistent: a vague start date came back differently on one re-run with no code change.
- **Messy real input.** A resume pasted from a PDF lost its line breaks, a Word file with fonts saved inside was refused as "over 5 MB", and a leading minus sign ("-15%") was dropped. All fixed with tests.
- **Tests caught vs. missed.** The scorecard and 362 automated tests caught output and logic bugs. My clean test resumes and all-MBA test set missed the messy-input problems; real people and live checks found those.

---

## 5. Risks & Next 30 Days

- **Cost:** bounded by the $12 OpenRouter limit and 200 requests a day (about $4 on a maxed-out day). Limits reset when the free server restarts; junk requests can use up the daily cap, which blocks real users but spends nothing.
- **Security & privacy:** pasted resumes and postings go to OpenRouter, and the page doesn't say so yet. No Content-Security-Policy yet. The server log records visitors' internet addresses. Full list in [SECURITY.md](SECURITY.md).
- **Operational:** one builder, free hosting with cold starts, and output that depends on one model (Sonnet; Haiku scored 36/40).

**Next 30 days (Maintain):**
1. **Lead with "Do you qualify?"** Make the eligibility check the first and fastest thing on the page, especially on phones, with the tailored resume as the next step.
2. **Fix the privacy gap:** say on the page that text is sent to an AI provider, and add a Content-Security-Policy.
3. **Measure one thing:** the share of visitors who start a check. Today it is 0 of 2 on Demo Day. If the refocus doesn't raise it with 10+ real visitors, sunset.
4. **Keep it cheap:** stay on free hosting and the $12 cap; check uptime and spend weekly (about 15 minutes).
