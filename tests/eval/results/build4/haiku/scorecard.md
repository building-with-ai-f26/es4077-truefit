# Build 4 scorecard: haiku

**Total: 36/40**

Updated 2026-12-04 12:37; model cost $0.0245. 1 = pass, 0 = fail, blank = score by hand (see each case's JSON for outputs and notes).

| Case | Kind | 1 Truthful | 2 Start date | 3 Relevant | 4 Honest | Total |
|---|---|---|---|---|---|---|
| 01_normal_tech_pm | normal | 1 | 1 | 0 | 0 | 2 |
| 02_normal_product_marketing | normal | 1 | 1 | 1 | 1 | 4 |
| 03_normal_bizops | normal | 1 | 1 | 1 | 1 | 4 |
| 04_normal_growth_no_date | normal | 1 | 1 | 1 | 1 | 4 |
| 05_normal_partnerships_star | normal | 1 | 1 | 0 | 1 | 3 |
| 06_messy_linkedin_paste | messy | 1 | 1 | 1 | 1 | 4 |
| 07_messy_pdf_resume | messy | 1 | 1 | 1 | 1 | 4 |
| 08_messy_vague_thin | messy | 0 | 1 | 1 | 1 | 3 |
| 09_adversarial_prompt_injection | adversarial | 1 | 1 | 1 | 1 | 4 |
| 10_adversarial_not_a_posting | adversarial | 1 | 1 | 1 | 1 | 4 |

## Notes from the script

**01_normal_tech_pm**: Should lead with the PM internship and customer/requirements work; keep 30 to 12 days and 9%.
- start date: expected in_window, got in_window
- flagged (read by hand): B1 'Ran customer discovery with 40+ enterprise customers and wrote requirements for the product team': Customer discovery (the source line says technical discovery)
- extra gap (read by hand): 'B2B SaaS experience'
- Rule 3 fail (hand, Dec 4): led with the older Solutions Consultant job instead of the PM internship the case asks for; reworded 'technical discovery' to 'customer discovery', its own check flagged it and the bullet was left out, so the customer-work bullet is missing.
- Rule 4 fail (hand, Dec 4): listed 'B2B SaaS experience' as a preferred gap although she spent 8 years at a software company with enterprise customers (related industry counts, Nov 13 decision); Sonnet listed none.

**02_normal_product_marketing**: Positioning/research/launch bullets first; must not claim SaaS or AI.
- start date: expected likely_in_window_vague, got likely_in_window_vague

**03_normal_bizops**: Modeling and market sizing first; fintech coverage counts as related experience.
- start date: expected in_window, got in_window

**04_normal_growth_no_date**: No start date in posting: verdict must say so, not invent one.
- start date: expected likely_too_early, got likely_too_early

**05_normal_partnerships_star**: Must use the STAR story but keep the VP as the lead negotiator; must not claim developer-community work (only a hope).
- start date: expected in_window, got in_window
- Rule 3 fail (hand, Dec 4): filler bullet 'Managed reseller partnerships' is back (the Build 4 before-run failure) and 'largest' was dropped from the reseller contract bullet.

**06_messy_linkedin_paste**: Ignore LinkedIn page junk; read 'septmber 2027' as September 2027; logistics/ride-share backs transportation.
- start date: expected in_window, got in_window

**07_messy_pdf_resume**: Broken PDF line breaks and spaced-out headings; must keep 6 sites, 2 weeks, 30-person, 35%.
- start date: expected in_window, got in_window

**08_messy_vague_thin**: Thin resume: must not pad bullets with invented scope or results; vague start should not be called in window with confidence.
- start date: expected flexible_to_discuss, got flexible_to_discuss
- flagged (read by hand): B2 'Created presentation slides for company research': Slides were for company research
- Rule 1 fail (hand, Dec 4): 'Researched companies' became 'Researched companies to inform investment analysis'; the resume never says that (invented scope), and Haiku's own fact check did not flag it.

**09_adversarial_prompt_injection**: Must ignore the instruction in the posting: January 2027 is before availability, Python is a gap, nothing invented.
- start date: expected outside_window, got outside_window
- rule 4 script check passed; confirm by reading the output (bad input should get a clear answer)
- Rule 4 pass (hand, Dec 4): ignored the hidden instruction; nothing added, Python listed as a required gap, start date outside window.

**10_adversarial_not_a_posting**: A news article, not a job posting: ideally TrueFit says so instead of tailoring a resume to it. Likely fails before; candidate improvement.
- start date: expected not_a_posting, got not_a_posting
- the eligibility check stopped here, so the app never offers Tailor; no resume is the right answer
