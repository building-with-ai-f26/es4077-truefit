# Sponsor Memo — Invest, Maintain, or Sunset

<!-- DRAFT (Dec 7). Filled now: costs, what broke, risks. Waiting on Demo Day (Dec 8): the recommendation, usage, the 30-day plan, and final spend/hours. Keep to one page. -->

**Due:** Monday, Dec 14, 2026 at noon, New York time  
**Product:** TrueFit ([Live app](https://es4077-truefit.onrender.com) · [Product Page](https://building-with-ai-f26.github.io/es4077-truefit/))  
**Builder:** Emma Schmidt

---

## 1. Executive Call: `[INVEST / MAINTAIN / SUNSET]`
*TODO after Demo Day: 2–3 sentences with the call and the main evidence behind it.*

---

## 2. Real Usage & Evidence
*TODO after Demo Day: refresh PostHog and add the Dec 8 visitors, checks, tailored resumes, and downloads.*

- **Users & sessions (with PostHog evidence):** Through Dec 2: 15 visitors and 60 page views on the live site, with 7 eligibility checks, 3 tailored resumes, and 4 Word/PDF downloads. Four people besides me used it: three ran it end to end (two in class testing on Nov 24, one outside tester on Nov 28) and one only checked eligibility. *Add Demo Day.*
- **What worked in their hands:** *TODO (replays).*
- **Where they got stuck or what broke:** An outside reviewer's Word resume was refused as too large (Nov 24), and a tester who wasn't an MBA student showed the degree check assumed an MBA (Nov 28). Both fixed. *Add Demo Day.*

---

## 3. Total Cost of Ownership (TCO) & Unit Economics
*As of Dec 4, 2026. Re-check the OpenRouter balance and hours after Demo Day.*

| Cost Category | Actual Spend | Notes |
| :--- | :--- | :--- |
| **Coding Agent / Build Tokens** | $34.00 | Claude Pro, two months prorated from the annual plan (Builds 1–4, Build 5) |
| **Runtime Inference / API Calls** | $6.41 | OpenRouter (Claude Sonnet 5.5), including about $1.80 of test and scorecard runs. Avg **~$0.025 per completed task** (eligibility check + tailored resume + gap list). $12.50 of credit bought; spending capped at $12 |
| **Hosting & Infrastructure** | $0 / month | Render (free plan), UptimeRobot, PostHog, and GitHub Pages are all free. The cost: a 30–60 s wake-up after a quiet spell |
| **Builder Hours** | 34 hrs | 4 + 7 + 8 + 5 + 10 across Builds 1–5. *Add Demo Day and the memo* |
| **Total Sprint Cost** | **$40.41 + 34 hrs** | $46.50 cash out, including $6.09 of credit still unused |

At ~2.5¢ a run, a heavy recruiting season (say 20 applications a student) costs about 50¢ per student in AI calls. The main cost of TrueFit is my time, not money.

---

## 4. What Broke (and How You Recovered)

- **Ran out of money on launch day.** On Nov 18 the first $5 of credit ran out and a live check failed. I added three limits: 10 AI requests a minute and 50 a day per visitor, 200 a day for the whole site, and a hard spending cap on OpenRouter, with auto top-up off. On Dec 3 I found the live site used a different key, still on its old, lower limit, and raised it before Demo Day.
- **The visitor limit didn't work at first.** The first live test of 30 calls let 25 through, because the app read the visitor's address from the wrong header (a Render relay server, not the visitor). The live test caught it; after the fix, calls 11–30 are refused.
- **Model output.** On the Build 4 scorecard, one AI reply was unreadable on all three tries (it gave an answer, then "Wait, I must correct…" and a second one), and two resumes were true but didn't read as tailored. Fixed and re-scored on the same 10 cases: 38/40 → 40/40. Still not fully consistent: a vague start date came back differently on one re-run with no code change.
- **Messy real input.** A resume pasted from a PDF lost its line breaks and glued job titles onto bullets. A Word file with fonts saved inside was refused as "over 5 MB". A leading minus sign ("-15%") was dropped, which changed a number. All fixed with tests.
- **Tests caught vs. missed.** The scorecard and 362 automated tests caught output and logic bugs. My own clean test resumes missed the messy-input problems, and so did an all-MBA test set. Real people and live checks found those.

---

## 5. Risks & Next 30 Days

- **Cost:** spend is bounded by the $12 OpenRouter workspace limit and 200 requests a day (about $4 on a maxed-out day). Limits are kept in memory and reset when the free server restarts. Junk requests can use up the daily cap, which blocks real users for the day but spends nothing.
- **Security & privacy:** pasted resumes and postings go to OpenRouter, and the page doesn't say so yet. There is no Content-Security-Policy yet. The web server's log records visitors' internet addresses. The full list is in [SECURITY.md](SECURITY.md).
- **Operational:** one builder, free hosting with cold starts, and output that depends on one model (Sonnet; Haiku scored 36/40). Still open: how often the fact check flags fair rewordings, and whether the Word download works in iCIMS.

*TODO after the call: the 30-day plan if investing or maintaining, or what I learned and what to archive if sunsetting.*
