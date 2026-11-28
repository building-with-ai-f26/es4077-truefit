"""Eligibility beyond the start date: degree, work authorization, and years of experience.

The model only finds and quotes what the posting states (in the same call as the start-date check).
Python confirms every quote is in the posting. Degree gets a verdict: Python reads the degrees on the
student's own Education lines and quotes the line it used (without a resume, it assumes the MBA the
student is finishing). Work authorization and years of experience are information only: TrueFit reports
what the posting says and never asks the student about visas or their work history.
"""

import re
from dataclasses import dataclass

from app.quotes import quote_in

VERDICT_LABELS = {
    "meets": "Meets",
    "doesnt_meet": "Doesn't meet",
    "unclear": "Unclear",
    "not_stated": "Not stated",
    "info": "For your information",  # shown with a label naming what the posting says
}

REQUIREMENT_NAMES = {
    "degree": "Degree",
    "work_authorization": "Sponsorship",
    "years_experience": "Years of experience",
}

DEGREE_LEVELS = {"bachelors", "masters_or_mba", "phd", "other", "not_stated"}
AUTH_STANCES = {"no_sponsorship", "sponsors", "must_be_authorized", "citizenship_required", "not_stated"}
YEARS_LEVELS = {"required", "preferred", "not_stated"}

NOTE_UNDERGRAD = ("This role looks aimed at undergraduates. TrueFit is built for MBA and graduate roles, "
                  "so check the posting before applying.")
NOTE_PHD = "This role requires a PhD."
NOTE_OTHER_DEGREE = "This role asks for a specific degree TrueFit doesn't check. Make sure yours counts."

STANCE_LABELS = {
    "no_sponsorship": "No sponsorship",
    "sponsors": "Sponsors visas",
    "must_be_authorized": "Ask recruiter",
    "citizenship_required": "Citizenship required",
}
STANCE_NOTES = {
    "no_sponsorship": "The employer won't sponsor a visa. If you'll need sponsorship, this role likely isn't open to you.",
    "sponsors": "The employer says visa sponsorship is available.",
    "must_be_authorized": ("The posting asks for work authorization but doesn't say whether it sponsors visas. "
                           "If you'll need sponsorship, ask the recruiter."),
    "citizenship_required": "This role requires citizenship (or similar), so check before applying.",
}
NOTE_YEARS_REQUIRED = "Required. Compare it with your own full-time experience before applying."
NOTE_YEARS_PREFERRED = "Preferred, not required."

NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
                "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15}


# Degrees TrueFit can recognize, by kind. Abbreviations need their periods or a field ("MS in") where a
# bare one could be a state in a school's address (Cambridge, MA; Baltimore, MD; Starkville, MS).
DEGREE_PATTERNS = {
    "phd": r"\bPh\.?\s?D\b|\bdoctorate\b|\bdoctoral\b",
    "jd": r"\bJ\.\s?D\.|\bJD\b|\bjuris doctor\b",
    "md": r"\bM\.\s?D\.|\bdoctor of medicine\b",
    "mba": r"\bMBA\b|\bM\.B\.A\b|\bmaster of business administration\b",
    "masters": (r"\bmaster['’]?s\b|\bmasters\b|\bmaster of\b|\bM\.(?:S|A|Sc|Eng|P\.?P|P\.?A|P\.?H|F\.?A)\.|"
                r"\b(?:MS|MA)\s+(?:in|of)\b|\b(?:MSc|MEng|MPP|MPA|MPH|MFA|MSF|MFin|MSBA|MIM|LLM|LL\.M)\b"),
    "bachelors": (r"\bbachelor['’]?s\b|\bbachelors\b|\bbachelor of\b|\bB\.(?:A|S|Sc|Eng|B\.?A)\.|"
                  r"\b(?:BA|BS|BSc|BBA|BEng|BSE)\b|\bundergraduate degree\b|\bA\.B\.|\bS\.B\."),
}
DEGREE_REGEX = {kind: re.compile(pattern, re.IGNORECASE) for kind, pattern in DEGREE_PATTERNS.items()}
DEGREE_NAMES = {"phd": "PhD", "jd": "J.D.", "md": "M.D.", "mba": "MBA", "masters": "master's degree",
                "bachelors": "bachelor's degree"}
DOCTORAL = {"phd", "jd", "md"}
GRADUATE = {"phd", "jd", "md", "mba", "masters"}
PREFERRED_WORDS = re.compile(r"\b(prefer\w*|a plus|plus\b|nice to have|ideally|bonus|desired|desirable)", re.IGNORECASE)


def degree_kinds(text: str) -> list[str]:
    """The kinds of degree a line names, e.g. ["jd"] for "Harvard Law School, J.D., 2019"."""
    kinds = [kind for kind, regex in DEGREE_REGEX.items() if regex.search(text)]
    if "mba" in kinds and "masters" in kinds and not re.search(r"\bmaster['’]?s\b(?! of business)", text, re.IGNORECASE):
        kinds.remove("masters")  # "Master of Business Administration" is just the MBA
    return kinds


def resume_degrees(lines) -> dict[str, str]:
    """Each kind of degree the student's Education lines name, with the first line naming it. Falls back to
    every resume line when there's no Education heading."""
    resume = [line for line in lines if line.source == "resume" and line.kind != "heading"]
    education = [line for line in resume if "education" in (line.section or "").lower()] or resume
    found: dict[str, str] = {}
    for line in education:
        for kind in degree_kinds(line.text):
            found.setdefault(kind, line.text)
    return found


@dataclass
class Requirement:
    key: str
    verdict: str
    quote: str | None = None
    note: str | None = None
    label: str | None = None  # overrides the verdict's label on information-only rows
    detail: str | None = None  # what an information-only row found, e.g. "no_sponsorship" or "required:5"
    evidence: list[dict] | None = None  # more quoted lines shown under the quote: [{"quote", "source", "from"}]

    def to_dict(self) -> dict:
        return {
            "requirement": self.key,
            "name": REQUIREMENT_NAMES[self.key],
            "verdict": self.verdict,
            "verdict_label": self.label or VERDICT_LABELS[self.verdict],
            "quote": self.quote,
            "note": self.note,
            "detail": self.detail,
            "evidence": self.evidence or [],
        }


def _verified_quote(item, posting: str) -> str | None:
    quote = item.get("quote") if isinstance(item, dict) else None
    return quote.strip() if isinstance(quote, str) and quote.strip() and quote_in(posting, quote) else None


def _number_in(quote: str, n: int) -> bool:
    """The minimum the model reported must be written in the quote itself (digits or a word)."""
    if re.search(rf"(?<![\d.]){n}(?![\d])", quote):
        return True
    return any(NUMBER_WORDS[w] == n for w in re.findall(r"[a-z]+", quote.lower()) if w in NUMBER_WORDS)


def degree_requirement(raw, audience, posting: str, resume_lines=None) -> Requirement:
    # The undergraduate check (already in the start-date call) wins: it's a clearer signal than a degree line.
    if isinstance(audience, dict) and audience.get("level") == "undergraduate":
        quote = _verified_quote(audience, posting)
        if quote:
            return Requirement("degree", "unclear", quote, NOTE_UNDERGRAD)
    level = raw.get("level") if isinstance(raw, dict) else None
    quote = _verified_quote(raw, posting)
    if level not in DEGREE_LEVELS or level == "not_stated" or not quote:
        return Requirement("degree", "not_stated")
    if resume_lines is None:  # no resume sent: assume the MBA the student is finishing
        if level in ("bachelors", "masters_or_mba"):
            return Requirement("degree", "meets", quote)  # an MBA meets a bachelor's, master's, or MBA requirement
        if level == "phd":
            return Requirement("degree", "doesnt_meet", quote, NOTE_PHD)
        return Requirement("degree", "unclear", quote, NOTE_OTHER_DEGREE)

    has = resume_degrees(resume_lines)
    row = _degree_from_resume(level, quote, has)
    preferred = _verified_quote({"quote": raw.get("preferred_quote")}, posting) if isinstance(raw, dict) else None
    if preferred and preferred != quote:
        _add_preferred(row, preferred, has)
    return row


def _shows(kind: str, line: str) -> dict:
    return {"quote": line, "source": f"From your resume: {DEGREE_NAMES[kind]}", "from": "resume"}


def _degree_from_resume(level: str, quote: str, has: dict[str, str]) -> Requirement:
    """The degree row from the posting's degree and the degrees on the student's own Education lines."""
    wanted = [k for k in degree_kinds(quote) if k in GRADUATE]
    if level == "bachelors":
        kind = next((k for k in DEGREE_NAMES if k in has), None)  # any degree meets a bachelor's minimum
        if kind:
            return Requirement("degree", "meets", quote, evidence=[_shows(kind, has[kind])])
        return Requirement("degree", "unclear", quote, "TrueFit couldn't find a degree on your resume. Make sure yours counts.")
    if level == "masters_or_mba":
        accepted = ["mba"] if wanted == ["mba"] else ["mba", "masters"]
        kind = next((k for k in accepted if k in has), None)
        if kind:
            return Requirement("degree", "meets", quote, evidence=[_shows(kind, has[kind])])
        doctoral = next((k for k in DOCTORAL if k in has), None)
        if doctoral:
            return Requirement("degree", "unclear", quote,
                               f"Your resume shows a {DEGREE_NAMES[doctoral]}. Check with the recruiter that it counts.",
                               evidence=[_shows(doctoral, has[doctoral])])
        name = "an MBA" if accepted == ["mba"] else "a master's or MBA"
        return Requirement("degree", "unclear", quote, f"TrueFit couldn't find {name} on your resume. Make sure yours counts.")
    if level == "phd":
        if "phd" in has:
            return Requirement("degree", "meets", quote, evidence=[_shows("phd", has["phd"])])
        return Requirement("degree", "doesnt_meet", quote, NOTE_PHD)
    # "other": a specific professional degree such as a J.D. or M.D.
    named = [k for k in wanted if k in DOCTORAL]
    if not named:
        return Requirement("degree", "unclear", quote, NOTE_OTHER_DEGREE)
    kind = next((k for k in named if k in has), None)
    if kind:
        return Requirement("degree", "meets", quote, evidence=[_shows(kind, has[kind])])
    names = " or ".join(DEGREE_NAMES[k] for k in named)
    if PREFERRED_WORDS.search(quote):
        return Requirement("degree", "unclear", quote,
                           f"A {names} is preferred, not required, so not having one usually won't rule you out.")
    return Requirement("degree", "doesnt_meet", quote, f"This role requires a {names}, and your resume doesn't show one.")


def _add_preferred(row: Requirement, preferred: str, has: dict[str, str]) -> None:
    """A higher degree the posting prefers (e.g. "JD preferred" when a bachelor's is required): show the
    posting's words, and the student's line when they have it. Preferred never changes the verdict."""
    kinds = [k for k in degree_kinds(preferred) if k in GRADUATE]
    kind = next((k for k in kinds if k in has), None)
    extra = [{"quote": preferred, "source": "Preferred, from the posting", "from": "posting"}]
    shown = {e["quote"] for e in row.evidence or []}
    if kind and has[kind] not in shown:
        extra.append(_shows(kind, has[kind]))
    elif kind:  # the resume line is already shown for the required degree: put the posting's words first
        row.evidence = [e for e in row.evidence if e["quote"] != has[kind]]
        extra.append(_shows(kind, has[kind]))
    elif kinds:
        extra[0]["source"] = "Preferred, from the posting. Your resume doesn't show it; that usually won't rule you out."
    row.evidence = (row.evidence or []) + extra


def work_authorization_requirement(raw, posting: str) -> Requirement:
    """Information only: what the posting says about visas."""
    stance = raw.get("stance") if isinstance(raw, dict) else None
    quote = _verified_quote(raw, posting)
    if stance not in AUTH_STANCES or stance == "not_stated" or not quote:
        return Requirement("work_authorization", "not_stated")
    return Requirement("work_authorization", "info", quote, STANCE_NOTES[stance], STANCE_LABELS[stance], stance)


def years_requirement(raw, posting: str) -> Requirement:
    """Information only: the minimum years the posting asks for, and whether it's required or preferred."""
    level = raw.get("level") if isinstance(raw, dict) else None
    quote = _verified_quote(raw, posting)
    minimum = raw.get("min_years") if isinstance(raw, dict) else None
    if isinstance(minimum, float) and minimum.is_integer():
        minimum = int(minimum)
    if (level not in YEARS_LEVELS or level == "not_stated" or not quote
            or not isinstance(minimum, int) or isinstance(minimum, bool) or minimum < 1
            or not _number_in(quote, minimum)):
        return Requirement("years_experience", "not_stated")
    note = NOTE_YEARS_REQUIRED if level == "required" else NOTE_YEARS_PREFERRED
    return Requirement("years_experience", "info", quote, note, f"{minimum}+ years {level}", f"{level}:{minimum}")


def check_requirements(reply: dict, posting: str, resume_lines=None) -> list[Requirement]:
    raw = reply.get("requirements") if isinstance(reply.get("requirements"), dict) else {}
    return [
        degree_requirement(raw.get("degree"), reply.get("audience"), posting, resume_lines),
        work_authorization_requirement(raw.get("work_authorization"), posting),
        years_requirement(raw.get("years_experience"), posting),
    ]
