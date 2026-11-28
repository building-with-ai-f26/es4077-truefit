from app.resume_lines import split_lines

RESUME = """JANE DOE
EDUCATION
NYU Stern School of Business | MBA | May 2027

Experience:
Associate, Acme Corp | New York, NY | Jun 2022 – Jul 2025
- Grew regional revenue 12% by repricing 40 SKUs
"""


def test_blank_lines_skipped_and_ids_in_order():
    lines = split_lines(RESUME)
    assert [line.id for line in lines] == ["L1", "L2", "L3", "L4", "L5", "L6"]
    assert lines[5].text == "- Grew regional revenue 12% by repricing 40 SKUs"


def test_section_is_nearest_heading_above():
    lines = split_lines(RESUME)
    assert lines[2].section == "Education"
    assert lines[5].section == "Experience"


def test_notes_become_n_lines_split_into_sentences():
    lines = split_lines(RESUME, "- At Acme I also trained 3 new analysts. I built the pricing model in Excel.\n\nVolunteer tutor.")
    notes = [line for line in lines if line.source == "notes"]
    assert [(n.id, n.text) for n in notes] == [
        ("N1", "At Acme I also trained 3 new analysts."),
        ("N2", "I built the pricing model in Excel."),
        ("N3", "Volunteer tutor."),
    ]


def test_line_kinds_with_bullet_symbols():
    kinds = [line.kind for line in split_lines(RESUME)]
    assert kinds == ["contact", "heading", "header", "heading", "header", "bullet"]


def test_line_kinds_without_bullet_symbols():
    resume = """EXPERIENCE
Acme Corp
Senior Analyst
New York, NY | Jun 2022 – Jul 2025
Grew regional revenue 12% in 2024 by repricing 40 SKUs
Built Excel pricing model used by 3 regional teams"""
    kinds = [line.kind for line in split_lines(resume)]
    assert kinds == ["heading", "header", "header", "header", "bullet", "bullet"]


# A made-up resume pasted from a PDF: line breaks were lost, so headers are glued onto bullets.
GLUED = """Pat Lee 1 Main St, New York, NY | 555-0100 | pat@example.com EDUCATION STATE UNIVERSITY, School of Business New York, NY Master of Business Administration Aug. 2025 - Present Concentrations: Strategy, Finance
●Leadership: VP, Tech Club; Career Mentor (advising 10first-year students)RIVER COLLEGE Boston, MA Bachelor of Arts in Economics Aug. 2012 - May 2016 EXPERIENCE NORTHWIND Seattle, WA Product Intern June 2026 - Aug. 2026
●Built the team's first planning model, finding 30 gaps across 16 campaigns and better outputsCONTOSO New York, NY Marketing Manager June 2022 - Aug. 2025
●Drove 20% subscriber growth through 30 paid campaigns for top programming prioritiesMarketing Assistant May 2017 - June 2022
●Managed a $10M budget with Operations andFinance teams
FABRIKAM STUDIOS
New York, NY
Executive Assistant 2016 - 2017
●Coordinated 18 press screening eventsADDITIONAL
●Tools: Airtable, GitHub Copilot CLI, SQL"""


def test_restores_line_breaks_from_pdf_paste():
    lines = split_lines(GLUED)
    got = [(line.kind, line.section, line.text) for line in lines]
    assert got == [
        ("contact", None, "Pat Lee"),
        ("contact", None, "1 Main St, New York, NY | 555-0100 | pat@example.com"),
        ("heading", "Education", "EDUCATION"),
        ("header", "Education", "STATE UNIVERSITY, School of Business New York, NY Master of Business Administration Aug. 2025 - Present"),
        ("header", "Education", "Concentrations: Strategy, Finance"),
        ("bullet", "Education", "● Leadership: VP, Tech Club; Career Mentor (advising 10first-year students)"),
        ("header", "Education", "RIVER COLLEGE Boston, MA Bachelor of Arts in Economics Aug. 2012 - May 2016"),
        ("heading", "Experience", "EXPERIENCE"),
        ("header", "Experience", "NORTHWIND Seattle, WA Product Intern June 2026 - Aug. 2026"),
        ("bullet", "Experience", "● Built the team's first planning model, finding 30 gaps across 16 campaigns and better outputs"),
        ("header", "Experience", "CONTOSO New York, NY Marketing Manager June 2022 - Aug. 2025"),
        ("bullet", "Experience", "● Drove 20% subscriber growth through 30 paid campaigns for top programming priorities"),
        ("header", "Experience", "Marketing Assistant May 2017 - June 2022"),
        ("bullet", "Experience", "● Managed a $10M budget with Operations andFinance teams"),
        ("header", "Experience", "FABRIKAM STUDIOS"),
        ("header", "Experience", "New York, NY"),
        ("header", "Experience", "Executive Assistant 2016 - 2017"),
        ("bullet", "Experience", "● Coordinated 18 press screening events"),
        ("heading", "Additional", "ADDITIONAL"),
        ("bullet", "Additional", "● Tools: Airtable, GitHub Copilot CLI, SQL"),
    ]


def test_header_joined_to_a_bullet_by_a_space_is_split():
    resume = """EXPERIENCE
NORTHWIND Seattle, WA Product Intern June 2026 - Aug. 2026
● Prototyped an AI prompt tool with five interns, leading to better outputs AMERICAN EXPRESS New York, NY Marketing Manager June 2022 - Aug. 2025
● Drove 20% growth through 30 campaigns"""
    texts = [(line.kind, line.text) for line in split_lines(resume)][2:4]
    assert texts == [
        ("bullet", "● Prototyped an AI prompt tool with five interns, leading to better outputs"),
        ("header", "AMERICAN EXPRESS New York, NY Marketing Manager June 2022 - Aug. 2025"),
    ]


def test_pdf_wraps_and_letter_spaced_headings_are_repaired():
    """Build 4 case 7: a resume pasted from a PDF with spaced-out headings, a wrapped bullet, and a
    date range broken across two lines."""
    resume = """TAYLOR NGUYEN
taylor.nguyen@example.com
E D U C A T I O N
NYU Stern School of Business
MBA, Tech & Strategy Aug 2025 –
May 2027
E X P E R I E N C E
Program Manager , Proseware Inc. Dallas TX 2016 – 2025
▪ Coordinated launch of a new warehouse system across 6 sites with
engineering and operations teams, finishing 2 weeks early
▪ Cut defect backlog by 35%
S K I L L S Jira · Confluence"""
    got = [(line.kind, line.section, line.text) for line in split_lines(resume)]
    assert got == [
        ("contact", None, "TAYLOR NGUYEN"),
        ("contact", None, "taylor.nguyen@example.com"),
        ("heading", "Education", "EDUCATION"),
        ("header", "Education", "NYU Stern School of Business"),
        ("header", "Education", "MBA, Tech & Strategy Aug 2025 – May 2027"),
        ("heading", "Experience", "EXPERIENCE"),
        ("header", "Experience", "Program Manager , Proseware Inc. Dallas TX 2016 – 2025"),
        ("bullet", "Experience", "▪ Coordinated launch of a new warehouse system across 6 sites with "
                                 "engineering and operations teams, finishing 2 weeks early"),
        ("bullet", "Experience", "▪ Cut defect backlog by 35%"),
        ("heading", "Skills", "SKILLS"),
        ("header", "Skills", "Jira · Confluence"),
    ]


def test_capitalized_line_after_a_bullet_is_not_joined():
    resume = "EXPERIENCE\nAnalyst, Contoso | 2019 – 2025\n- Built models\nManager, Fabrikam | 2025 – Present\n- Led reviews"
    texts = [line.text for line in split_lines(resume)]
    assert "Manager, Fabrikam | 2025 – Present" in texts and "- Built models" in texts


def test_degree_initials_are_not_split_as_glued_headers():
    # "J.D." looked like a bullet ending "J." glued to a header starting "D. Aug. 2016 ..." (Nov 28).
    for degree in ("J.D.", "B.A.", "M.B.A.", "Ph.D.", "B.S."):
        lines = split_lines(f"Sam Rivera\nEDUCATION\nHARVARD LAW SCHOOL Cambridge, MA {degree} Aug. 2016 - May 2019")
        assert [line.text for line in lines][-1] == f"HARVARD LAW SCHOOL Cambridge, MA {degree} Aug. 2016 - May 2019"
