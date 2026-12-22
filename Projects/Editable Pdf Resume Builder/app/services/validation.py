"""Server-side validation and sanitising of resume payloads.

``clean_resume_data`` accepts an untrusted dict (from the editor / REST API) and
returns ``(clean_data, errors)``. ``clean_data`` always has the full, well-formed
structure so it can safely be rendered even when ``errors`` is not empty.
"""
import re
from urllib.parse import urlparse

from .catalog import DEFAULT_TEMPLATE, PROFICIENCY_LEVELS, SKILL_KEYS, TEMPLATES

MAX_ENTRIES = 30
MAX_SKILLS_PER_CATEGORY = 40
SUMMARY_MAX = 1000

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+()\-.\s]{5,30}$")
MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
YEAR_RE = re.compile(r"^(19|20)\d{2}$")
HOST_RE = re.compile(r"^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+(:\d{1,5})?$")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*://")
CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _text(value, max_len, label, errors, multiline=False):
    if value is None:
        return ""
    if not isinstance(value, str):
        value = str(value)
    value = CTRL_RE.sub("", value).replace("\r\n", "\n").replace("\r", "\n")
    if not multiline:
        value = " ".join(value.split())
    value = value.strip()
    if len(value) > max_len:
        errors.append(f"{label} must be at most {max_len} characters (currently {len(value)}).")
        value = value[:max_len]
    return value


def _url(value, label, errors):
    value = _text(value, 255, label, errors)
    if not value:
        return ""
    if not SCHEME_RE.match(value):
        if ":" in value.split("/")[0] and not re.match(r"^[^/]*:\d+(/|$)", value):
            errors.append(f"{label} must be a valid http(s) link.")
            return ""
        value = "https://" + value
    parsed = urlparse(value)
    host = parsed.netloc.rsplit("@", 1)[-1]
    if parsed.scheme not in ("http", "https") or not HOST_RE.match(host) or " " in value:
        errors.append(f"{label} must be a valid http(s) link.")
        return ""
    return value


def _entries(raw, spec, label, errors):
    """Clean a list of dict entries according to ``spec`` {field: (max_len, multiline)}."""
    out = []
    if not isinstance(raw, list):
        return out
    if len(raw) > MAX_ENTRIES:
        errors.append(f"{label}: at most {MAX_ENTRIES} entries are allowed.")
        raw = raw[:MAX_ENTRIES]
    for idx, item in enumerate(raw, start=1):
        if not isinstance(item, dict):
            continue
        entry_label = f"{label} #{idx}"
        entry = {}
        for field, (max_len, multiline) in spec.items():
            entry[field] = _text(item.get(field), max_len, f"{entry_label} {field.replace('_', ' ')}",
                                 errors, multiline)
        entry["_label"] = entry_label
        out.append((entry, item))
    return out


def _skills(raw, errors):
    result = {}
    raw = raw if isinstance(raw, dict) else {}
    for key in SKILL_KEYS:
        value = raw.get(key, [])
        if isinstance(value, str):
            value = value.split(",")
        if not isinstance(value, list):
            value = []
        items, seen = [], set()
        for item in value:
            name = _text(item, 80, "Skill", errors)
            if name and name.lower() not in seen:
                seen.add(name.lower())
                items.append(name)
        if len(items) > MAX_SKILLS_PER_CATEGORY:
            errors.append(f"At most {MAX_SKILLS_PER_CATEGORY} skills per category are allowed.")
            items = items[:MAX_SKILLS_PER_CATEGORY]
        result[key] = items
    return result


def _nonblank(entry, fields):
    return any(entry.get(f) for f in fields)


def clean_resume_data(raw):
    errors = []
    raw = raw if isinstance(raw, dict) else {}

    title = _text(raw.get("title"), 150, "Resume title", errors)
    if not title:
        errors.append("Resume title is required.")
        title = "Untitled Resume"

    template = raw.get("template")
    if template not in TEMPLATES:
        template = DEFAULT_TEMPLATE if template in (None, "") else template
        if template not in TEMPLATES:
            errors.append("Unknown template selected.")
            template = DEFAULT_TEMPLATE

    # Personal information
    p_raw = raw.get("personal") if isinstance(raw.get("personal"), dict) else {}
    personal = {
        "full_name": _text(p_raw.get("full_name"), 120, "Full name", errors),
        "job_title": _text(p_raw.get("job_title"), 120, "Job title", errors),
        "email": _text(p_raw.get("email"), 255, "Email", errors),
        "phone": _text(p_raw.get("phone"), 40, "Phone", errors),
        "location": _text(p_raw.get("location"), 120, "Location", errors),
        "linkedin": _url(p_raw.get("linkedin"), "LinkedIn", errors),
        "github": _url(p_raw.get("github"), "GitHub", errors),
        "portfolio": _url(p_raw.get("portfolio"), "Portfolio", errors),
    }
    if not personal["full_name"]:
        errors.append("Full name is required.")
    if personal["email"] and not EMAIL_RE.match(personal["email"]):
        errors.append("Email address is not valid.")
    if personal["phone"] and not PHONE_RE.match(personal["phone"]):
        errors.append("Phone may only contain digits, spaces and + ( ) - . (5-30 characters).")

    summary = _text(raw.get("summary"), SUMMARY_MAX, "Professional summary", errors, multiline=True)
    interests = _text(raw.get("interests"), 500, "Interests", errors, multiline=False)

    # Experience
    experience = []
    spec = {"company": (150, False), "role": (150, False), "location": (120, False),
            "start_date": (7, False), "end_date": (7, False), "responsibilities": (3000, True)}
    for entry, item in _entries(raw.get("experience"), spec, "Experience", errors):
        entry["is_current"] = bool(item.get("is_current"))
        if not (_nonblank(entry, ["company", "role", "location", "start_date", "end_date",
                                  "responsibilities"])):
            continue
        label = entry.pop("_label")
        if not entry["company"] and not entry["role"]:
            errors.append(f"{label}: enter a company or a job role.")
        for f in ("start_date", "end_date"):
            if entry[f] and not MONTH_RE.match(entry[f]):
                errors.append(f"{label}: {f.replace('_', ' ')} must be a valid month.")
                entry[f] = ""
        if entry["is_current"]:
            entry["end_date"] = ""
        elif entry["start_date"] and entry["end_date"] and entry["end_date"] < entry["start_date"]:
            errors.append(f"{label}: end date is before the start date.")
        experience.append(entry)

    # Education
    education = []
    spec = {"institution": (150, False), "degree": (150, False), "department": (150, False),
            "graduation_year": (4, False), "grade": (40, False)}
    for entry, _item in _entries(raw.get("education"), spec, "Education", errors):
        if not _nonblank(entry, list(spec)):
            continue
        label = entry.pop("_label")
        if not entry["institution"]:
            errors.append(f"{label}: institution is required.")
        if entry["graduation_year"] and not YEAR_RE.match(entry["graduation_year"]):
            errors.append(f"{label}: graduation year must be a 4-digit year.")
            entry["graduation_year"] = ""
        education.append(entry)

    # Projects
    projects = []
    spec = {"title": (150, False), "description": (2000, True), "technologies": (300, False)}
    for entry, item in _entries(raw.get("projects"), spec, "Project", errors):
        entry["url"] = _url(item.get("url"), f"{entry['_label']} URL", errors)
        if not _nonblank(entry, ["title", "description", "technologies", "url"]):
            continue
        label = entry.pop("_label")
        if not entry["title"]:
            errors.append(f"{label}: title is required.")
        projects.append(entry)

    # Certifications
    certifications = []
    spec = {"name": (150, False), "issuer": (150, False), "year": (4, False)}
    for entry, _item in _entries(raw.get("certifications"), spec, "Certification", errors):
        if not _nonblank(entry, list(spec)):
            continue
        label = entry.pop("_label")
        if not entry["name"]:
            errors.append(f"{label}: name is required.")
        if entry["year"] and not YEAR_RE.match(entry["year"]):
            errors.append(f"{label}: year must be a 4-digit year.")
            entry["year"] = ""
        certifications.append(entry)

    # Spoken languages
    languages = []
    spec = {"name": (60, False), "proficiency": (40, False)}
    for entry, _item in _entries(raw.get("languages"), spec, "Language", errors):
        if not _nonblank(entry, list(spec)):
            continue
        label = entry.pop("_label")
        if not entry["name"]:
            errors.append(f"{label}: name is required.")
        if entry["proficiency"] and entry["proficiency"] not in PROFICIENCY_LEVELS:
            errors.append(f"{label}: unknown proficiency level.")
            entry["proficiency"] = ""
        languages.append(entry)

    # Achievements
    achievements = []
    for entry, _item in _entries(raw.get("achievements"), {"text": (300, False)}, "Achievement", errors):
        entry.pop("_label")
        if entry["text"]:
            achievements.append(entry)

    data = {
        "title": title,
        "template": template,
        "personal": personal,
        "summary": summary,
        "experience": experience,
        "education": education,
        "skills": _skills(raw.get("skills"), errors),
        "projects": projects,
        "certifications": certifications,
        "languages": languages,
        "achievements": achievements,
        "interests": interests,
    }
    for lst in ("experience", "education", "projects", "certifications", "languages", "achievements"):
        for e in data[lst]:
            e.pop("_label", None)
    # de-duplicate while keeping order
    seen, unique = set(), []
    for e in errors:
        if e not in seen:
            seen.add(e)
            unique.append(e)
    return data, unique
