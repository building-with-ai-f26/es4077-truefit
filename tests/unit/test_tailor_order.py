"""Education goes first while the student is in school, after Experience once they've finished (outside tester, Nov 28)."""

from datetime import date

from app.resume_lines import split_lines
from app.tailor import currently_enrolled

TODAY = date(2026, 11, 28)


def resume(education_line: str) -> list:
    return split_lines(f"""Jordan Lee
EDUCATION
{education_line}
EXPERIENCE
Acme Corp New York, NY Associate Jun 2019 – Present
- Built an Excel pricing model adopted by 3 regional teams""")


def test_still_in_school_puts_education_first():
    for line in ("NYU Stern MBA Aug 2025 – May 2027", "State University MBA Aug. 2025 - Present",
                 "Law School J.D. Candidate, 2027", "State University MBA (expected Dec 2026)",
                 "State University MBA 2026"):
        assert currently_enrolled(resume(line), TODAY), line


def test_finished_school_puts_experience_first():
    for line in ("Harvard Law School J.D. Aug 2016 – May 2019", "River College BA Economics 2012 - 2016",
                 "State University MBA May 2026"):
        assert not currently_enrolled(resume(line), TODAY), line


def test_no_dates_keeps_education_first():
    assert currently_enrolled(resume("Harvard Law School, J.D."), TODAY)
    assert currently_enrolled(split_lines("Jordan Lee\nEXPERIENCE\nAcme Corp Associate 2019 – 2024\n- Built a model"), TODAY)
