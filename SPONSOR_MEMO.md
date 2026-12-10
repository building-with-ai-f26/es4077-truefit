# Sponsor Memo — Continue, Pause, or Kill

**Product:** TrueFit ([Live app](https://es4077-truefit.onrender.com) · [Product Page](https://building-with-ai-f26.github.io/es4077-truefit/)) · **Builder:** Emma Schmidt · **Data as of:** Dec 10, 2026

## 1. Recommendation: `CONTINUE`
TrueFit works (40/40 on my scorecard) and costs almost nothing to run. What's unproven is demand: 4 outside users ran it, and Demo Day visitors scanned it but had no time to try it. I want to continue for 30 days to test it with 10 MBA students who are actively applying, and decide from that whether it's worth more.

## 2. What I Realistically Need
- **Not more AI.** Sonnet already scores 40/40 on my scorecard. What's missing is evidence from real users, not a smarter model.
- **10 actively applying MBA students** using their own postings and resumes. I'll recruit them through Stern's Tech Club (STA), where I'm VP of Corporate Relations and know plenty of people willing to try it, so no stakeholder meeting is needed.
- **A recruiter or hiring manager** who screens MBA resumes, for an hour: would TrueFit's tailored resumes pass their screen? My scorecard checks that bullets are truthful and match the posting, not that they persuade a recruiter.
- **A small build:** a notice that pasted text goes to an AI provider, before more people use it.

## 3. Costs

| Next 3 months | Cost | Notes |
| :--- | :--- | :--- |
| **Fixed:** Claude Pro | $51 | $17/month on the annual plan; I build with it |
| **Fixed:** hosting, analytics, uptime | $0 | Render, PostHog, UptimeRobot free plans; no domain needed |
| **Variable:** per completed run | ~$0.025 | Claude Sonnet 5.5, the model my evals say is good enough (Haiku: 36/40) |
| **10-student test** | ~$5 | 10 students × 20 applications; covered by credit I already bought |

A full recruiting season costs a student about 50¢. The trade-off of free hosting is a 30–60 s wake-up after quiet spells. **Spent so far:** $40.54 ($34 Claude Pro + $6.54 OpenRouter) and 37 hours.

## 4. Evidence So Far (PostHog, Nov 18 – Dec 10)
- **Funnel:** 19 visitors → 8 eligibility checks → 4 tailored resumes → 5 downloads (incl. my tests). Three of four outside users ran it end to end without help.
- **Replays (text masked):** one outside user's replay shows a full run through the gap list. At Demo Day, visitors scanned the QR code on phones, but with presentations still going they had no time to try it and didn't come back. No visits since.
- **Read:** the low Demo Day numbers say more about timing than interest. At Demo Day, TrueFit was the only resume app that checks eligibility and shows where each bullet came from.

## 5. What Broke and How I Recovered
- **AI credit ran out on launch day.** My phone test failed; I'd mistaken a $10 spending *limit* for a balance. Bought credit and added a hard $12 cap.
- **Per-person limit didn't hold.** A 30-request test let 25 through instead of 10: the app counted the host's servers as the visitor. Fixed; a re-test blocked 11–30.
- **Weak AI answers.** My 10-case scorecard flagged one unreadable answer and two untailored resumes. Tighter instructions took it from 38 to 40/40.
- **Messy real resumes.** Real users hit what my clean test resumes missed (lost line breaks, a Word file refused as "too big," "-15%" becoming "15%"). Each fixed with a test.

## 6. Risks & 30-Day Plan
- **Risks:** pasted text goes to OpenRouter without a notice yet, and there's no Content-Security-Policy ([SECURITY.md](SECURITY.md)); one builder; cost bounded by the $12 cap and 200 AI requests a day.
- **Plan:** (1) add the privacy notice; (2) run the 10-student test with STA members and the recruiter review; (3) track whether students come back for the eligibility check, the tailored resume, or both, and lead with the winner; (4) **kill it if fewer than half of the 10 finish a run.**
