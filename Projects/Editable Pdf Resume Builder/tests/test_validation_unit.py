from app.services.validation import clean_resume_data
from app.utils import bullet_lines, date_range, fmt_month, rich_text


def test_clean_handles_garbage_input():
    data, errors = clean_resume_data("not a dict")
    assert errors and data["personal"]["full_name"] == ""
    data, errors = clean_resume_data({"experience": "nope", "skills": 5, "personal": []})
    assert data["experience"] == [] and set(data["skills"]) == {"technical", "programming", "frameworks", "databases", "tools"}


def test_control_characters_removed():
    data, _ = clean_resume_data({"title": "T", "personal": {"full_name": "A\x00B\x07C"}})
    assert data["personal"]["full_name"] == "ABC"


def test_entry_count_limit():
    data, errors = clean_resume_data({"title": "T", "personal": {"full_name": "A"},
                                      "achievements": [{"text": str(i)} for i in range(40)]})
    assert any("at most 30" in e for e in errors) and len(data["achievements"]) == 30


def test_formatting_helpers():
    assert fmt_month("2023-03") == "Mar 2023" and fmt_month("bad") == ""
    assert date_range({"start_date": "2020-01", "end_date": "", "is_current": True}) == "Jan 2020 \u2013 Present"
    assert bullet_lines("- one\n\u2022 two\n* three\n\n  four") == ["one", "two", "three", "four"]
    assert str(rich_text("**a** <b>")) == "<strong>a</strong> &lt;b&gt;"
