import pytest

from app.eligibility import check_requirements, degree_requirement, work_authorization_requirement, years_requirement

POSTING = (
    "Senior Associate, Pricing. Requirements: MBA required. 5+ years of experience in pricing or strategy. "
    "Candidates must be authorized to work in the U.S. without sponsorship now or in the future. "
    "SQL a plus. Two years of Tableau experience preferred."
)


# ---- Degree --------------------------------------------------------------

def test_mba_required_meets():
    r = degree_requirement({"level": "masters_or_mba", "quote": "MBA required."}, None, POSTING)
    assert (r.verdict, r.quote) == ("meets", "MBA required.")


def test_bachelors_minimum_meets_for_mba_student():
    posting = "Analyst. Bachelor's degree required, 4+ years of experience."
    assert degree_requirement({"level": "bachelors", "quote": "Bachelor's degree required"}, None, posting).verdict == "meets"


def test_phd_doesnt_meet():
    posting = "Research Scientist. PhD in economics required."
    assert degree_requirement({"level": "phd", "quote": "PhD in economics required."}, None, posting).verdict == "doesnt_meet"


def test_undergraduate_audience_is_unclear_with_its_quote():
    posting = "Analyst Program for students pursuing a Bachelor's degree. Bachelor's degree required."
    audience = {"level": "undergraduate", "quote": "students pursuing a Bachelor's degree"}
    r = degree_requirement({"level": "bachelors", "quote": "Bachelor's degree required."}, audience, posting)
    assert (r.verdict, r.quote) == ("unclear", "students pursuing a Bachelor's degree")


def test_degree_quote_not_in_posting_is_not_stated():
    r = degree_requirement({"level": "phd", "quote": "PhD required"}, None, POSTING)
    assert (r.verdict, r.quote) == ("not_stated", None)


# ---- Work authorization (information only) ---------------------------------

AUTH_QUOTE = "Candidates must be authorized to work in the U.S. without sponsorship now or in the future."


def test_no_sponsorship_is_reported_not_judged():
    r = work_authorization_requirement({"stance": "no_sponsorship", "quote": AUTH_QUOTE}, POSTING).to_dict()
    assert (r["verdict"], r["verdict_label"], r["detail"]) == ("info", "No sponsorship", "no_sponsorship")
    assert r["quote"] == AUTH_QUOTE


@pytest.mark.parametrize("stance, label", [
    ("sponsors", "Sponsors visas"),
    ("must_be_authorized", "Ask recruiter"),
    ("citizenship_required", "Citizenship required"),
])
def test_each_stance_has_a_label(stance, label):
    posting = "Associate. The quoted line."
    r = work_authorization_requirement({"stance": stance, "quote": "The quoted line."}, posting).to_dict()
    assert (r["verdict"], r["verdict_label"]) == ("info", label)


def test_auth_without_quote_is_not_stated():
    assert work_authorization_requirement({"stance": "no_sponsorship", "quote": None}, POSTING).verdict == "not_stated"


def test_unknown_stance_is_not_stated():
    assert work_authorization_requirement({"stance": "maybe", "quote": AUTH_QUOTE}, POSTING).verdict == "not_stated"


# ---- Years of experience (information only) ---------------------------------

YEARS = {"min_years": 5, "level": "required", "quote": "5+ years of experience in pricing or strategy."}


def test_required_years_are_reported_not_judged():
    r = years_requirement(YEARS, POSTING).to_dict()
    assert (r["verdict"], r["verdict_label"], r["detail"]) == ("info", "5+ years required", "required:5")


def test_preferred_years():
    raw = {"min_years": 2, "level": "preferred", "quote": "Two years of Tableau experience preferred."}
    r = years_requirement(raw, POSTING).to_dict()
    assert (r["verdict_label"], r["detail"]) == ("2+ years preferred", "preferred:2")


def test_years_number_must_be_in_the_quote():
    raw = {"min_years": 3, "level": "required", "quote": "5+ years of experience in pricing or strategy."}
    assert years_requirement(raw, POSTING).verdict == "not_stated"


@pytest.mark.parametrize("minimum", [0, -2, "5", True, None])
def test_bad_minimum_is_not_stated(minimum):
    assert years_requirement({**YEARS, "min_years": minimum}, POSTING).verdict == "not_stated"


# ---- All three -----------------------------------------------------------

def test_missing_requirements_block_is_all_not_stated():
    rows = check_requirements({"mentions": []}, POSTING)
    assert [r.key for r in rows] == ["degree", "work_authorization", "years_experience"]
    assert {r.verdict for r in rows} == {"not_stated"}


def test_model_verdicts_are_ignored():
    reply = {"requirements": {"degree": {"level": "masters_or_mba", "quote": "MBA required.", "verdict": "doesnt_meet"}}}
    assert check_requirements(reply, POSTING)[0].verdict == "meets"


# ---- Degree read from the student's own resume (outside tester, Nov 28) -----

from app.eligibility import degree_kinds  # noqa: E402
from app.resume_lines import split_lines  # noqa: E402

JD_RESUME = split_lines("""Sam Rivera
EDUCATION
HARVARD LAW SCHOOL Cambridge, MA J.D. Aug. 2016 - May 2019
RIVER COLLEGE Boston, MA B.A. in Economics 2012 - 2016
EXPERIENCE
CONTOSO New York, NY Associate June 2019 - Present
- Negotiated 12 vendor contracts worth $4M""")
MBA_RESUME = split_lines("""Jordan Lee
EDUCATION
NYU Stern School of Business, MBA Candidate Aug 2025 - May 2027
EXPERIENCE
Acme Corp, Associate 2019 - 2025
- Built a pricing model""")


def test_jd_named_in_posting_meets_with_the_resume_line():
    posting = "Policy Associate. JD preferred. Strong writing."
    r = degree_requirement({"level": "other", "quote": "JD preferred"}, None, posting, JD_RESUME).to_dict()
    assert (r["verdict"], r["quote"]) == ("meets", "JD preferred")
    assert r["evidence"] == [{"quote": "HARVARD LAW SCHOOL Cambridge, MA J.D. Aug. 2016 - May 2019",
                              "source": "From your resume: J.D.", "from": "resume"}]


def test_jd_preferred_without_one_is_unclear_not_a_dealbreaker():
    posting = "Policy Associate. JD preferred. Strong writing."
    r = degree_requirement({"level": "other", "quote": "JD preferred"}, None, posting, MBA_RESUME)
    assert r.verdict == "unclear" and "preferred, not required" in r.note


def test_jd_required_without_one_doesnt_meet():
    posting = "Staff Attorney. JD required. Bar admission."
    r = degree_requirement({"level": "other", "quote": "JD required"}, None, posting, MBA_RESUME)
    assert r.verdict == "doesnt_meet" and "J.D." in r.note


def test_preferred_degree_on_top_of_a_bachelors_shows_the_resume_line():
    posting = "Associate. Bachelor's degree required; JD preferred."
    raw = {"level": "bachelors", "quote": "Bachelor's degree required", "preferred_quote": "JD preferred"}
    r = degree_requirement(raw, None, posting, JD_RESUME)
    assert r.verdict == "meets"
    assert [e["source"] for e in r.evidence] == ["Preferred, from the posting", "From your resume: J.D."]


def test_preferred_quote_not_in_posting_is_dropped():
    posting = "Associate. Bachelor's degree required."
    raw = {"level": "bachelors", "quote": "Bachelor's degree required", "preferred_quote": "JD preferred"}
    r = degree_requirement(raw, None, posting, MBA_RESUME)
    assert [e["source"] for e in r.evidence] == ["From your resume: MBA"]


def test_mba_required_meets_from_an_mba_candidate_line():
    r = degree_requirement({"level": "masters_or_mba", "quote": "MBA required."}, None, POSTING, MBA_RESUME)
    assert r.verdict == "meets" and r.evidence[0]["quote"].startswith("NYU Stern")


def test_mba_required_with_only_a_jd_is_unclear():
    r = degree_requirement({"level": "masters_or_mba", "quote": "MBA required."}, None, POSTING, JD_RESUME)
    assert r.verdict == "unclear" and "J.D." in r.note


def test_no_degree_on_resume_is_unclear():
    lines = split_lines("Pat Lee\nEXPERIENCE\nAcme Corp, Associate 2019 - 2025\n- Built a pricing model")
    posting = "Analyst. Bachelor's degree required, 4+ years of experience."
    r = degree_requirement({"level": "bachelors", "quote": "Bachelor's degree required"}, None, posting, lines)
    assert r.verdict == "unclear"


def test_state_abbreviations_are_not_degrees():
    assert degree_kinds("Cambridge, MA") == [] and degree_kinds("Baltimore, MD") == []
    assert degree_kinds("Master of Business Administration") == ["mba"]
    assert degree_kinds("Master’s in Finance") == ["masters"]
