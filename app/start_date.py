"""Start-date check (User Story 1).

The model only finds and quotes start-date text. Python checks the quote and decides the verdict.
When a posting gives no start date but quotes a graduation window, that window is used instead:
jobs for graduates start after graduation, so it is evidence, never a stated date.
The same model call also quotes the posting's other hard requirements, which app/eligibility.py checks.
"""

import calendar
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app import eligibility, llm
from app.availability import Availability, parse_availability
from app.errors import ApiError
from app.quotes import quote_in
from app.resume_lines import split_lines

VERDICT_LABELS = {
    "in_window": "In window",
    "outside_window": "Outside window",
    "partly_in_window": "Partly in window",
    "likely_in_window_vague": "Likely in window (vague)",
    "flexible_to_discuss": "Flexible / to discuss",
    "likely_too_early": "Likely too early",
    "not_stated": "Not stated",  # kept so older results and analytics still have a label
}

NOTE_VAGUE = "Exact date not specified"
NOTE_PASSED = "This date has already passed"
NOTE_TOO_EARLY = "The role starts before you're available"
NOTE_GRADUATION = "No start date is listed, but this role is for people graduating through {month}, so it starts after graduation."
NOTE_GRADUATION_EARLY = "No start date is listed. This role is for people graduating by {month}, before you're available."
NOTE_NO_DATE_LATER = ("No start date is listed, which usually means they want someone as soon as possible, "
                      "before you're available in {month}. Ask the recruiter whether the role could start later.")
NOTE_NO_DATE_NOW = ("No start date is listed, which usually means as soon as possible. You can start now, "
                    "so it likely fits; confirm with the recruiter.")
NOTE_DIFFERENT = "Different start dates are listed (for example, for different roles or offices). See each one below."

# Season → (first month, last month). Winter runs Dec of the year before through Feb.
SEASONS = {"spring": (3, 5), "summer": (6, 8), "fall": (9, 11), "autumn": (9, 11), "winter": (12, 2), "year": (1, 12)}
KINDS = {"exact_date", "month", "range", "season", "immediate", "flexible", "graduation"}


@dataclass
class Mention:
    quote: str
    kind: str
    start: date | None
    end: date | None
    role_hint: str | None = None
    is_vague: bool = False
    verdict: str | None = None
    note: str | None = None

    def to_dict(self) -> dict:
        return {
            "quote": self.quote,
            "kind": self.kind,
            "start": self.start.isoformat() if self.start else None,
            "end": self.end.isoformat() if self.end else None,
            "role_hint": self.role_hint,
            "is_vague": self.is_vague,
            "verdict": self.verdict,
            "verdict_label": VERDICT_LABELS.get(self.verdict),
            "note": self.note,
        }


@dataclass
class StartDateResult:
    verdict: str
    availability: Availability
    mentions: list[Mention] = field(default_factory=list)
    note: str | None = None
    undergrad_quote: str | None = None  # set when the posting is aimed at undergraduates
    requirements: list[eligibility.Requirement] = field(default_factory=list)  # degree, work authorization, years

    def to_dict(self) -> dict:
        return {
            "verdict": self.verdict,
            "verdict_label": VERDICT_LABELS[self.verdict],
            "availability": self.availability.to_dict(),
            "mentions": [m.to_dict() for m in self.mentions],
            "note": self.note,
            "undergrad_warning": {"quote": self.undergrad_quote} if self.undergrad_quote else None,
            "requirements": [r.to_dict() for r in self.requirements],
        }


def today_ny() -> date:
    """'Today' for ASAP and passed-date checks, in New York time."""
    return datetime.now(ZoneInfo("America/New_York")).date()


# ---- Turning model output into date intervals ------------------------------

def _parse_day_or_month(value, *, as_end: bool) -> date | None:
    """Accept 'YYYY-MM-DD' or 'YYYY-MM'. A bare month means its first (or, for an end, last) day."""
    if not isinstance(value, str):
        return None
    try:
        if len(value) == 10:
            return date.fromisoformat(value)
        if len(value) == 7:
            year, month = int(value[:4]), int(value[5:7])
            day = calendar.monthrange(year, month)[1] if as_end else 1
            return date(year, month, day)
    except ValueError:
        return None
    return None


def _month_bounds(d: date) -> tuple[date, date]:
    return date(d.year, d.month, 1), date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])


def _season_bounds(season, year) -> tuple[date, date] | None:
    if not isinstance(season, str) or season.lower() not in SEASONS:
        return None
    try:
        year = int(year)
    except (TypeError, ValueError):
        return None
    first, last = SEASONS[season.lower()]
    start_year = year - 1 if first > last else year
    return date(start_year, first, 1), date(year, last, calendar.monthrange(year, last)[1])


def normalize_mention(raw: dict, today: date) -> Mention | None:
    """Build a Mention from one model-returned item, or None if it's unusable."""
    if not isinstance(raw, dict):
        return None
    kind = raw.get("kind")
    quote = raw.get("quote")
    if kind not in KINDS or not isinstance(quote, str):
        return None
    role_hint = raw.get("role_hint") if isinstance(raw.get("role_hint"), str) else None
    start = end = None
    is_vague = False

    if kind == "exact_date":
        start = _parse_day_or_month(raw.get("start"), as_end=False)
        if start is None or len(raw["start"]) != 10:
            return None
        end = start
    elif kind == "month":
        first = _parse_day_or_month(raw.get("start"), as_end=False)
        if first is None:
            return None
        start, end = _month_bounds(first)
    elif kind == "range":
        start = _parse_day_or_month(raw.get("start"), as_end=False)
        end = _parse_day_or_month(raw.get("end"), as_end=True)
        if start is None or end is None or end < start:
            return None
    elif kind == "season":
        bounds = _season_bounds(raw.get("season"), raw.get("year"))
        if bounds is None:
            return None
        start, end = bounds
        is_vague = True
    elif kind == "immediate":
        start = end = today
    elif kind == "graduation":
        # The latest graduation month matters most: it's the last cohort the role hires.
        # The end can be a month or a season ("Spring 2027" ends in May 2027).
        start = _parse_day_or_month(raw.get("start"), as_end=False)
        season_end = _season_bounds(raw.get("season"), raw.get("year"))
        end = _parse_day_or_month(raw.get("end"), as_end=True) or (season_end and season_end[1])
        if end is None and start is not None:
            end = _month_bounds(start)[1]
        if end is None:
            return None
        start = start or date(end.year, end.month, 1)
        is_vague = True
    # "flexible" has no dates.

    return Mention(quote=quote.strip(), kind=kind, start=start, end=end, role_hint=role_hint, is_vague=is_vague)


# ---- Verdict rules (data-model.md §Verdict rules) --------------------------

def _mention_verdict(m: Mention, a: Availability, today: date) -> tuple[str, str | None]:
    vague_note = NOTE_VAGUE if m.is_vague else None

    if m.kind == "flexible":
        return "flexible_to_discuss", None
    if m.kind == "graduation":
        # The role hires people graduating as late as m.end, so it can start the month after.
        month = f"{calendar.month_name[m.end.month]} {m.end.year}"
        if a.mode == "flexible" or m.end + timedelta(days=1) >= a.start:
            return "in_window", NOTE_GRADUATION.format(month=month)
        return "outside_window", NOTE_GRADUATION_EARLY.format(month=month)
    if m.end < today:
        return "outside_window", NOTE_PASSED
    if m.kind == "immediate":
        available_now = a.mode == "flexible" or a.start <= today
        return ("in_window", None) if available_now else ("outside_window", NOTE_TOO_EARLY)
    if a.mode == "flexible":
        return "in_window", vague_note

    # Availability is open-ended: anything starting on or after the student's start month fits.
    if m.start >= a.start:
        return ("likely_in_window_vague", vague_note) if m.is_vague else ("in_window", None)
    if m.end >= a.start:
        return "partly_in_window", vague_note
    return "outside_window", None


def compute_verdict(mentions: list[Mention], availability: Availability, today: date) -> StartDateResult:
    # A stated start date always wins over a graduation window.
    if any(m.kind != "graduation" for m in mentions):
        mentions = [m for m in mentions if m.kind != "graduation"]
    if not mentions:
        # No start date usually means the role starts as soon as possible (decided Nov 12, 2026).
        if availability.mode == "flexible" or availability.start <= today:
            return StartDateResult("likely_in_window_vague", availability, [], NOTE_NO_DATE_NOW)
        month = f"{calendar.month_name[availability.start.month]} {availability.start.year}"
        return StartDateResult("likely_too_early", availability, [], NOTE_NO_DATE_LATER.format(month=month))

    for m in mentions:
        m.verdict, m.note = _mention_verdict(m, availability, today)

    verdicts = {m.verdict for m in mentions}
    if len(verdicts) == 1:
        notes = {m.note for m in mentions}
        return StartDateResult(mentions[0].verdict, availability, mentions, notes.pop() if len(notes) == 1 else None)
    return StartDateResult("partly_in_window", availability, mentions, NOTE_DIFFERENT)


# ---- Model extraction ------------------------------------------------------

EXTRACTION_PROMPT = """You read job postings and find when the job STARTS. If no start date is given, you instead find the graduation window candidates must fall in (e.g., "Must be graduating in December 2026 or Spring 2027"), because such jobs start after graduation. You also quote the posting's other hard requirements: degree, work authorization, and years of experience. Reply with one JSON object only.

Shape:
{"is_job_posting": true|false, "is_english": true|false,
 "audience": {"level": "undergraduate"|"graduate"|"not_stated", "quote": "..."},
 "mentions": [{"quote": "...", "kind": "...", "start": "...", "end": "...", "season": "...", "year": 2027, "role_hint": "..."}],
 "requirements": {
   "degree": {"level": "bachelors"|"masters_or_mba"|"phd"|"other"|"not_stated", "quote": "...", "preferred_quote": "..."},
   "work_authorization": {"stance": "no_sponsorship"|"sponsors"|"must_be_authorized"|"citizenship_required"|"not_stated", "quote": "..."},
   "years_experience": {"min_years": 3, "level": "required"|"preferred"|"not_stated", "quote": "..."}}}

Rules:
- Only the date the job itself starts. Ignore application deadlines, interview dates, event dates, posting dates, and end dates.
- "quote" MUST be copied character for character from the posting: the shortest phrase or sentence that states the start date. Do not paraphrase, fix typos, or change capitalization.
- Never invent or guess a date. If the posting gives neither a start date nor a graduation window, return "mentions": [].
- Graduation requirements are often listed under "Requirements", "What We Require", or "Qualifications". Check them.
- If no year is written, use a year only if the posting states it elsewhere (e.g., "MBA Class of 2027"). Otherwise set start to null.
- kind and fields:
  - "exact_date": a specific day. start = "YYYY-MM-DD".
  - "month": one month. start = "YYYY-MM".
  - "range": between two days or months. start and end = "YYYY-MM" or "YYYY-MM-DD".
  - "season": a season or only a year. season = "spring" | "summer" | "fall" | "winter" | "year"; year = the year as a number.
  - "immediate": "immediately", "ASAP", "as soon as possible", "immediate start".
  - "flexible": "flexible start date", "rolling start", "start date to be discussed".
  - "graduation": ONLY if the posting gives no start date at all, a window or deadline for when eligible candidates graduate, written with a month, e.g. "graduating between December 2026 and June 2027" or "expected graduation by May 2027". start and end = "YYYY-MM" (start null if only a "by" month). If the latest graduation time is a season ("Spring 2027"), set end null and give it as season and year. A class year alone ("Class of 2027") is not a graduation window.
  Use null for fields that don't apply.
- If different roles, offices, or programs start at different times, return one mention for each and name it in "role_hint". Otherwise role_hint is null.
- audience: who the role is aimed at. Use "undergraduate" if EITHER:
  (a) it targets people pursuing or just finishing a bachelor's degree, e.g. "pursuing a Bachelor's degree", "graduating with a Bachelor's degree between...", "undergraduate students", "graduating seniors", "BA/BS Class of 2027"; OR
  (b) it is a new-grad, campus, or early-career program (e.g., "new grads", "recent graduates", "early career program", "analyst program") and a bachelor's degree is the only degree it names.
  Use "graduate" if it names an MBA, master's, or other graduate degree (even as "preferred"). A bachelor's listed as the minimum for an experienced role (e.g., "Bachelor's degree required, 4+ years of experience") is "not_stated", not "undergraduate".
  "quote" is copied character for character, as for mentions: the line naming the bachelor's degree or the undergraduate/new-grad audience. Null for "not_stated".
- requirements: only what the posting itself states. Never infer a requirement from the job title, industry, or seniority. Each "quote" is copied character for character from the posting, the shortest phrase that states it; null when "not_stated".
  - degree: the minimum degree the posting requires. "Bachelor's required, MBA preferred" is "bachelors". An MBA or master's that is required, or the only degree named (even as preferred), is "masters_or_mba". "phd" only if a PhD is required. "other" for a specific professional degree such as a JD or MD. A class year or graduation window alone is "not_stated". "preferred_quote" is a higher or professional degree the posting prefers but doesn't require, when "level" names a lower one ("Bachelor's degree required; JD preferred" is level "bachelors", quote "Bachelor's degree required", preferred_quote "JD preferred"); null otherwise.
  - work_authorization: "no_sponsorship" if the employer will not sponsor or candidates must be authorized without sponsorship now or in the future. "sponsors" if it says visa sponsorship is available. "must_be_authorized" if it requires authorization to work but doesn't mention sponsorship. "citizenship_required" if it requires citizenship or a clearance that needs citizenship. Equal-opportunity statements are "not_stated".
  - years_experience: the minimum years of work experience. "3-5 years" is 3. "required" if stated as a requirement or listed under requirements or qualifications without a label; "preferred" if marked preferred, a plus, or nice to have. min_years is a whole number written in the quote; null when "not_stated". If several are listed, use the general one for the role, not one for a single skill or tool.
- is_job_posting is false if the text is not a job or internship posting. is_english is false if the posting is not in English."""


async def check_start_date(posting: str, availability_text: str | None, master_resume: str | None = None) -> StartDateResult:
    """master_resume, when sent, lets the degree row read the student's own Education lines (never sent to the model)."""
    today = today_ny()
    availability = parse_availability(availability_text, today)  # fail fast, before paying for a model call

    reply = await llm.call(EXTRACTION_PROMPT, f"Today's date: {today.isoformat()}\n\nJob posting:\n<<<\n{posting}\n>>>")

    if reply.get("is_job_posting") is False:
        raise ApiError(422, "not_a_posting", "That doesn't look like a job posting. Paste the full posting text.")
    if reply.get("is_english") is False:
        raise ApiError(422, "not_english", "TrueFit only supports postings in English for now.")

    raw_mentions = reply.get("mentions")
    mentions = []
    for raw in raw_mentions if isinstance(raw_mentions, list) else []:
        if not isinstance(raw, dict) or not quote_in(posting, raw.get("quote") or ""):
            continue  # Show the Source: a quote we can't find in the posting is never shown
        mention = normalize_mention(raw, today)
        if mention is not None:
            mentions.append(mention)

    result = compute_verdict(mentions, availability, today)
    result.undergrad_quote = _undergrad_quote(reply.get("audience"), posting)
    resume_lines = split_lines(master_resume) if master_resume and master_resume.strip() else None
    result.requirements = eligibility.check_requirements(reply, posting, resume_lines)
    return result


def _undergrad_quote(audience, posting: str) -> str | None:
    """The quoted line showing the posting targets undergraduates, if the model found one we can verify."""
    if not isinstance(audience, dict) or audience.get("level") != "undergraduate":
        return None
    quote = audience.get("quote")
    return quote.strip() if isinstance(quote, str) and quote_in(posting, quote) else None
