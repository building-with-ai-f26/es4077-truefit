# Sponsor Memo — Invest, Maintain, or Sunset

**Product:** TrueFit ([Live app](https://es4077-truefit.onrender.com) · [Product Page](https://building-with-ai-f26.github.io/es4077-truefit/)) · **Builder:** Emma Schmidt · **Data as of:** Dec 8, 2026

## 1. Recommendation: `MAINTAIN`
TrueFit works (40/40 on my scorecard) and costs almost nothing to run ($0 hosting, ~2.5¢ a run, hard $12 cap). But demand is untested: 4 outside users ran it, and neither new Demo Day visitor started a check. Keep it running and spend 30 days learning which part job seekers value before investing more.

## 2. Usage (PostHog, live site, Nov 18 – Dec 8)
- **Funnel:** 19 visitors → 8 eligibility checks → 4 tailored resumes → 5 downloads (incl. my tests). Four outside users: three ran it end to end without help, one only checked eligibility.
- **Replays (text masked):** one outside user's replay shows a full run, from posting through the gap list. At Demo Day, TrueFit was the only resume app that checks eligibility and shows where each bullet came from. Demo Day replays show visitors scanning the QR code on phones (one stayed ~2 minutes, one left after one view), but with presentations still going they had no time to try it and didn't come back. Since Dec 2, 4 new visitors opened it and none started a check.
- **Read:** the low Demo Day numbers say more about timing than about interest. A QR code mid-event isn't enough, and on a phone most people have no posting or resume at hand.

## 3. Costs (as of Dec 8)

| Category | Spend | Notes |
| :--- | :--- | :--- |
| Build tokens | $34.00 | Claude Pro, two months |
| Runtime / API | $6.54 | OpenRouter (Sonnet 5.5), incl. ~$1.80 of tests; **~$0.025 per completed run** |
| Hosting | $0 / month | Render free plan, PostHog, GitHub Pages; 30–60 s cold start |
| Hours | 37 | Builds 1–5 (34) + Demo Day and memo (3) |
| **Total** | **$40.54 + 37 hrs** | $46.50 cash out incl. $5.96 unused credit |

A 20-application recruiting season costs a student ~50¢. The real cost is my time.

## 4. What Broke, How I Found It, How I Recovered
- **AI credit ran out on launch day.** Found in my own phone test; checking OpenRouter showed I'd mistaken a $10 spending *limit* for a $10 balance. Bought credit, then added daily limits and a hard $12 cap.
- **Per-person limit didn't hold.** A 30-request test let 25 through instead of 10. The cause: the app counted the hosting company's servers as the visitor, so one person looked like several. Switched to the real visitor address; re-test blocked 11–30.
- **Weak AI answers.** My 10-case scorecard flagged one unreadable answer and two resumes that weren't tailored. Tightened the instructions: 38 → 40/40. Still open: vague start dates can flip between runs.
- **Messy real resumes.** Users hit what my clean test resumes missed: lost line breaks from PDF copy, a normal Word file refused as "too big," "-15%" becoming "15%." Each fixed with a test so it can't return.

## 5. Risks & 30-Day Plan
- **Cost:** bounded by the $12 cap and 200 requests/day (~$4 on a maxed-out day).
- **Security:** pasted text goes to OpenRouter and the page doesn't say so yet; no Content-Security-Policy ([SECURITY.md](SECURITY.md)).
- **Operational:** one builder, cold starts, one model (Haiku scored 36/40).

**Plan:** (1) test with 10 MBA students actively applying, using their own postings; (2) track whether they come back for the eligibility check, the tailored resume, or both, and lead with the winner; (3) **sunset if fewer than half finish a run**; (4) add a privacy notice; (5) stay on free hosting with the $12 cap and a 15-minute weekly check.
