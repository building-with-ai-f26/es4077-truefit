from app.errors import ModelUnavailable

POSTING = ("Strategy Associate, New York. We're hiring MBA graduates. Requirements: SQL required, "
           "strong Excel and financial modeling. Start date: July 13, 2027. Tableau a plus.")
MASTER = """EDUCATION
NYU Stern School of Business | MBA | Aug 2025 – May 2027
EXPERIENCE
Associate, Acme Corp | New York, NY | Jun 2022 – Jul 2025
Grew regional revenue 12% by repricing 40 SKUs, adding $1.2M in annual profit
Built Excel pricing model used by 3 regional teams
Presented quarterly pricing reviews to the VP of Sales"""
NOTES = "At Acme I also trained 2 new analysts on the pricing model."


def tailored(*bullets):
    return {"sections": [
        {"heading": "Education", "entries": [{"header_line_ids": ["L2"], "bullets": []}]},
        {"heading": "Experience", "entries": [{"header_line_ids": ["L4"], "bullets": list(bullets)}]},
    ]}


def supported(*ids, claims=None):
    claims = claims or {}
    return {"results": [{"bullet_id": i, "supported": i not in claims, "unsupported_claim": claims.get(i)} for i in ids]}


def post(client, **extra):
    return client.post("/api/tailor", json={"posting": POSTING, "master_resume": MASTER, **extra})


def test_traced_bullets_are_included_and_in_plain_text(client, fake_llm):
    fake_llm.queue(
        tailored({"text": "Repriced 40 SKUs, growing regional revenue 12% and adding $1.2M in profit", "source_line_ids": ["L5"]},
                 {"text": "Built an Excel pricing model adopted by 3 regional teams", "source_line_ids": ["L6"]}),
        supported("B1", "B2"))
    body = post(client).json()
    bullets = body["resume"]["sections"][1]["entries"][0]["bullets"]
    assert [(b["id"], b["status"], b["included"]) for b in bullets] == [("B1", "traced", True), ("B2", "traced", True)]
    assert body["resume_lines"][0] == {"id": "L1", "text": "EDUCATION", "section": "Education", "source": "resume", "kind": "heading"}
    assert body["resume"]["plain_text"].startswith("Education\nNYU Stern School of Business | MBA | Aug 2025 – May 2027\n\nExperience\n")
    assert "- Built an Excel pricing model adopted by 3 regional teams" in body["resume"]["plain_text"]


def test_invented_metric_and_skill_flagged_without_asking_model(client, fake_llm):
    fake_llm.queue(
        tailored({"text": "Grew regional revenue 20% by repricing 40 SKUs", "source_line_ids": ["L5"]},
                 {"text": "Used SQL to build a pricing model for 3 regional teams", "source_line_ids": ["L6"]},
                 {"text": "Built an Excel pricing model used by 3 regional teams", "source_line_ids": ["L6"]}),
        supported("B3"))
    body = post(client).json()
    bullets = body["resume"]["sections"][1]["entries"][0]["bullets"]
    assert [(b["status"], b["included"]) for b in bullets] == [("flagged", False), ("flagged", False), ("traced", True)]
    assert bullets[0]["flag_reason"] == '"20%" isn\'t in the cited lines'
    assert "sql" in bullets[1]["flag_reason"]
    assert '"bullets": [{"bullet_id": "B3"' in fake_llm.calls[1]["user"]  # only B3 reached the support check
    assert "20%" not in body["resume"]["plain_text"] and "SQL" not in body["resume"]["plain_text"]


def test_support_check_flags_overstated_bullet(client, fake_llm):
    fake_llm.queue(
        tailored({"text": "Led quarterly pricing reviews for the VP of Sales", "source_line_ids": ["L7"]}),
        supported("B1", claims={"B1": "Led the reviews"}))
    bullet = post(client).json()["resume"]["sections"][1]["entries"][0]["bullets"][0]
    assert (bullet["status"], bullet["flag_reason"], bullet["included"]) == ("flagged", "Led the reviews", False)


def test_missing_support_result_is_flagged(client, fake_llm):
    fake_llm.queue(tailored({"text": "Built an Excel pricing model", "source_line_ids": ["L6"]}), {"results": []})
    bullet = post(client).json()["resume"]["sections"][1]["entries"][0]["bullets"][0]
    assert bullet["status"] == "flagged"


def test_notes_can_back_a_bullet(client, fake_llm):
    fake_llm.queue(tailored({"text": "Trained 2 new analysts on the pricing model", "source_line_ids": ["N1"]}), supported("B1"))
    body = post(client, background_notes=NOTES).json()
    assert body["resume_lines"][-1]["id"] == "N1"
    assert body["resume"]["sections"][1]["entries"][0]["bullets"][0]["status"] == "traced"


def test_unusable_model_output_is_model_unavailable(client, fake_llm):
    fake_llm.queue({"sections": "nope"})
    r = post(client)
    assert r.status_code == 502
    assert r.json()["error"]["code"] == "model_unavailable"


def test_support_check_failure_is_model_unavailable(client, fake_llm):
    fake_llm.queue(tailored({"text": "Built an Excel pricing model", "source_line_ids": ["L6"]}), ModelUnavailable)
    assert post(client).status_code == 502


def test_short_resume_rejected_before_model_call(client, fake_llm):
    r = client.post("/api/tailor", json={"posting": POSTING, "master_resume": "Too short"})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "master_resume_too_short"
    assert fake_llm.calls == []


def test_verify_bullet_flags_edit_adding_team_size(client, fake_llm):
    r = client.post("/api/verify-bullet", json={"bullet_text": "Led a team of 8 to reprice 40 SKUs",
                                                "source_line_ids": ["L5"], "posting": POSTING, "master_resume": MASTER})
    assert r.json() == {"status": "flagged", "source_line_ids": ["L5"], "flag_reason": '"8" isn\'t in the cited lines'}


def test_verify_bullet_traced_edit(client, fake_llm):
    fake_llm.queue(supported("B1"))
    r = client.post("/api/verify-bullet", json={"bullet_text": "Repriced 40 SKUs to grow regional revenue 12%",
                                                "source_line_ids": ["L5"], "posting": POSTING, "master_resume": MASTER})
    assert r.json()["status"] == "traced"


def test_long_writing_accepted_up_to_limit(client, fake_llm):
    fake_llm.queue(tailored({"text": "Built an Excel pricing model", "source_line_ids": ["L6"]}), supported("B1"))
    assert post(client, background_notes="I built things. " * 3000).status_code == 200  # ~48,000 chars
    r = post(client, background_notes="x" * 50_001)
    assert r.json()["error"]["code"] == "background_writing_too_long"


def test_year_and_employer_from_role_header_are_allowed(client, fake_llm):
    fake_llm.queue(tailored({"text": "At Acme Corp from 2022, built an Excel pricing model", "source_line_ids": ["L6"]}),
                   supported("B1"))
    body = post(client).json()
    assert body["resume"]["sections"][1]["entries"][0]["bullets"][0]["status"] == "traced"
    support_request = fake_llm.calls[1]["user"]
    assert '"role_context": ["Associate, Acme Corp | New York, NY | Jun 2022 – Jul 2025"]' in support_request


def test_verify_bullet_uses_header_context(client, fake_llm):
    fake_llm.queue(supported("B1"))
    r = client.post("/api/verify-bullet", json={"bullet_text": "In 2022, built an Excel pricing model", "source_line_ids": ["L6"],
                                                "header_line_ids": ["L4"], "posting": POSTING, "master_resume": MASTER})
    assert r.json()["status"] == "traced"


def test_header_lines_returned_as_bullets_move_back_to_the_header(client, fake_llm):
    # The model files the job line (L4) as a bullet and gives the entry no header.
    fake_llm.queue(
        {"sections": [{"heading": "Experience", "entries": [{"header_line_ids": [], "bullets": [
            {"text": "Associate, Acme Corp | New York, NY | Jun 2022 – Jul 2025", "source_line_ids": ["L4"]},
            {"text": "Built an Excel pricing model adopted by 3 regional teams", "source_line_ids": ["L6"]}]}]}]},
        supported("B1"))
    body = post(client).json()
    entry = body["resume"]["sections"][0]["entries"][0]
    assert entry["header_line_ids"] == ["L4"]
    assert [b["text"] for b in entry["bullets"]] == ["Built an Excel pricing model adopted by 3 regional teams"]
    assert body["resume"]["plain_text"] == (
        "Experience\nAssociate, Acme Corp | New York, NY | Jun 2022 – Jul 2025\n"
        "- Built an Excel pricing model adopted by 3 regional teams\n")


def test_entry_without_header_gets_the_header_lines_above_its_bullets(client, fake_llm):
    fake_llm.queue(
        {"sections": [{"heading": "Experience", "entries": [{"header_line_ids": [], "bullets": [
            {"text": "Presented quarterly pricing reviews to the VP of Sales", "source_line_ids": ["L7"]}]}]}]},
        supported("B1"))
    entry = post(client).json()["resume"]["sections"][0]["entries"][0]
    assert entry["header_line_ids"] == ["L4"]


def test_sections_follow_the_master_resume_and_contact_goes_on_top(client, fake_llm):
    master = """Pat Lee | pat@example.com | 555-0100
EDUCATION
STATE UNIVERSITY New York, NY MBA Aug. 2025 - Present
● Leadership: VP, Tech Club
EXPERIENCE
CONTOSO New York, NY Marketing Manager June 2022 - Aug. 2025
● Drove 20% subscriber growth through 30 paid campaigns"""
    # The model files the school's leadership entry under Experience and treats the contact line as a header.
    fake_llm.queue(
        {"sections": [{"heading": "Experience", "entries": [
            {"header_line_ids": ["L1", "L3"], "bullets": [{"text": "Served as VP of the Tech Club", "source_line_ids": ["L4"]}]},
            {"header_line_ids": ["L6"], "bullets": [{"text": "Drove 20% subscriber growth through 30 paid campaigns", "source_line_ids": ["L7"]}]},
        ]}]},
        supported("B1", "B2"))
    body = client.post("/api/tailor", json={"posting": POSTING, "master_resume": master}).json()
    assert [s["heading"] for s in body["resume"]["sections"]] == ["Education", "Experience"]
    assert body["resume"]["plain_text"].startswith(
        "Pat Lee\npat@example.com | 555-0100\n\nEducation\nSTATE UNIVERSITY New York, NY MBA Aug. 2025 – Present\n")


def test_two_entries_for_the_same_job_merge(client, fake_llm):
    fake_llm.queue(
        {"sections": [{"heading": "Experience", "entries": [
            {"header_line_ids": ["L4"], "bullets": [{"text": "Built an Excel pricing model adopted by 3 regional teams", "source_line_ids": ["L6"]}]},
            {"header_line_ids": ["L4"], "bullets": [{"text": "Presented quarterly pricing reviews to the VP of Sales", "source_line_ids": ["L7"]}]},
        ]}]},
        supported("B1", "B2"))
    entries = post(client).json()["resume"]["sections"][0]["entries"]
    assert len(entries) == 1 and len(entries[0]["bullets"]) == 2


def _with_fields(fields):
    return {"sections": [{"heading": "Experience", "entries": [{"header_line_ids": ["L4"], "header_fields": {"L4": fields},
        "bullets": [{"text": "Built an Excel pricing model adopted by 3 regional teams", "source_line_ids": ["L6"]}]}]}]}


def test_header_parts_render_as_two_lines(client, fake_llm):
    fake_llm.queue(_with_fields({"organization": "Acme Corp", "location": "New York, NY",
                                 "title": "Associate", "dates": "Jun 2022 – Jul 2025"}), supported("B1"))
    body = post(client).json()
    assert body["resume"]["plain_text"].startswith(
        "Experience\nAcme Corp | New York, NY\nAssociate | Jun 2022 – Jul 2025\n- Built")


def test_invented_or_incomplete_header_parts_fall_back_to_the_line(client, fake_llm):
    # "Director" isn't in the line, so the parts are dropped and the line shows as written.
    fake_llm.queue(_with_fields({"organization": "Acme Corp", "location": "New York, NY",
                                 "title": "Director", "dates": "Jun 2022 – Jul 2025"}), supported("B1"))
    assert post(client).json()["resume"]["plain_text"].startswith(
        "Experience\nAssociate, Acme Corp | New York, NY | Jun 2022 – Jul 2025\n")
    # Parts that leave out words from the line ("Associate") also fall back.
    fake_llm.queue(_with_fields({"organization": "Acme Corp", "dates": "Jun 2022 – Jul 2025"}), supported("B1"))
    assert post(client).json()["resume"]["plain_text"].startswith(
        "Experience\nAssociate, Acme Corp | New York, NY | Jun 2022 – Jul 2025\n")


def test_ordinary_posting_words_go_to_the_meaning_check_and_can_flag(client, fake_llm):
    import json
    posting = POSTING + " Hands-on financial forecasting required."
    fake_llm.queue(
        tailored({"text": "Built an Excel forecasting model adopted by 3 regional teams", "source_line_ids": ["L6"]}),
        supported("B1", claims={"B1": "Forecasting"}))
    body = client.post("/api/tailor", json={"posting": posting, "master_resume": MASTER}).json()
    sent = json.loads(fake_llm.calls[1]["user"])["bullets"][0]
    assert sent["words_to_verify"] == ["forecasting"]
    bullet = body["resume"]["sections"][1]["entries"][0]["bullets"][0]
    assert (bullet["status"], bullet["included"], bullet["flag_reason"]) == ("flagged", False, "Forecasting")


def test_finished_school_puts_experience_before_education(client, fake_llm):
    master = """Pat Lee | pat@example.com
EDUCATION
HARVARD LAW SCHOOL Cambridge, MA J.D. Aug. 2016 - May 2019
EXPERIENCE
CONTOSO New York, NY Associate June 2019 - Present
● Drove 20% subscriber growth through 30 paid campaigns"""
    fake_llm.queue(
        {"sections": [
            {"heading": "Education", "entries": [{"header_line_ids": ["L4"], "bullets": []}]},
            {"heading": "Experience", "entries": [
                {"header_line_ids": ["L6"], "bullets": [{"text": "Drove 20% subscriber growth through 30 paid campaigns", "source_line_ids": ["L7"]}]}]},
        ]},
        supported("B1"))
    body = client.post("/api/tailor", json={"posting": POSTING, "master_resume": master}).json()
    assert [s["heading"] for s in body["resume"]["sections"]] == ["Experience", "Education"]
