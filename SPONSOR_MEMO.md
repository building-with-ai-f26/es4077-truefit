# Sponsor Memo — Invest, Maintain, or Sunset

**Due:** Monday, Dec 14, 2026 at noon, New York time  
**Product:** TrueFit ([Live app](https://es4077-truefit.onrender.com) · [Product Page](https://building-with-ai-f26.github.io/es4077-truefit/))  
**Builder:** Emma Schmidt

---

## 1. Executive Call: `MAINTAIN`
TrueFit works (40/40 on my scorecard) and costs almost nothing to keep running ($0 hosting, ~2.5¢ a run, a hard $12 cap). But demand is untested, not proven: 4 outside users ran it, and on Demo Day 2 new visitors opened it and neither started. Keep it running and spend the next 30 days finding out which part real job seekers value, before investing more.

---

## 2. Real Usage & Evidence

- **Users & sessions (PostHog):** Through Dec 2: 15 visitors, 60 page views, 7 eligibility checks, 3 tailored resumes, 4 downloads. Four people besides me used it; three ran it end to end and one only checked eligibility. **Demo Day (Dec 8):** 2 new visitors, both on phones; one stayed about 2 minutes, the other left after one view. Neither started a check.
- **What worked in their hands:** Three of four outside users went from posting to tailored resume without help. Compared with the other resume apps at Demo Day, TrueFit was the only one that (1) checks eligibility (start date, years of experience, degree) and (2) lets you review and edit the resume in the app, seeing where each bullet came from.
- **Where they got stuck:** A Word resume was refused as too large, and the degree check assumed an MBA. Both fixed. On Demo Day, TrueFit was shown as a slide only, last of several resume apps near the end of 50+ presentations; my read is it blended in. A QR code was not enough to get people to try it, and on a phone most people have no posting or resume at hand.

---

## 3. Total Cost of Ownership (TCO) & Unit Economics
*As of Dec 8, 2026.*

| Cost Category | Actual Spend | Notes |
| :--- | :--- | :--- |
| **Coding Agent / Build Tokens** | $34.00 | Claude Pro, two months prorated |
| **Runtime Inference / API Calls** | $6.54 | OpenRouter (Claude Sonnet 5.5), incl. ~$1.80 of tests. **~$0.025 per completed task**; capped at $12 |
| **Hosting & Infrastructure** | $0 / month | Render free plan, UptimeRobot, PostHog, GitHub Pages. Cost: a 30–60 s wake-up after quiet spells |
| **Builder Hours** | 37 hrs | 4 + 7 + 8 + 5 + 10 across Builds 1–5, plus 3 for Demo Day and this memo |
| **Total Sprint Cost** | **$40.54 + 37 hrs** | $46.50 cash out, incl. $5.96 of unused credit |

A heavy recruiting season (20 applications) costs about 50¢ per student in AI calls. The main cost is my time, not money.

---

## 4. What Broke (and How You Recovered)

- **Ran out of money on launch day.** The first $5 of credit ran out and a live check failed. I added per-visitor and site-wide request limits and a hard spending cap, with auto top-up off.
- **The visitor limit didn't work at first.** A live test let 25 of 30 calls through because the app read the wrong address header. After the fix, calls 11–30 are refused.
- **Model output.** One reply was unreadable on all three tries, and two resumes didn't read as tailored. Fixed: 38/40 → 40/40 on the same cases. A vague start date still varies between runs.
- **Messy real input.** PDF pastes lost line breaks, a Word file was wrongly refused as too big, and "-15%" lost its minus sign. All fixed with tests.
- **Tests caught vs. missed.** 362 automated tests and the scorecard caught logic and output bugs; real people found the messy-input problems my clean test resumes missed.

---

## 5. Risks & Next 30 Days

- **Cost:** bounded by the $12 cap and 200 AI requests a day (about $4 on a maxed-out day).
- **Privacy & security:** pasted text goes to OpenRouter and the page doesn't say so yet; no Content-Security-Policy. Details in [SECURITY.md](SECURITY.md).
- **Operational:** one builder, free hosting with cold starts, and one model (Sonnet; Haiku scored 36/40).

**Next 30 days:**
1. **Test with real job seekers:** 10 MBA students who are actively applying, using their own postings and resumes.
2. **Learn which part they value:** track whether they use and come back for the eligibility check, the tailored resume, or both. If one clearly matters more, lead with it.
3. **Set a sunset line:** if fewer than half of the 10 finish a run, sunset.
4. **Close the privacy gap:** tell users their text goes to an AI provider.
5. **Keep it cheap:** free hosting, the $12 cap, and a 15-minute weekly check of uptime and spend.
