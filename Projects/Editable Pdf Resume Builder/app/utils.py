"""Jinja filters, helpers shared across blueprints."""
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse

from flask import request
from markupsafe import Markup, escape

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_BULLET_RE = re.compile(r"^\s*(?:[-\u2022]|\*(?=\s))\s*")


def rich_text(value):
    """Escape text, then allow **bold**, *italic* and line breaks. Always XSS-safe."""
    s = str(escape(value or ""))
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)
    return Markup(s.replace("\n", "<br>"))


def plain_text(value):
    """Strip the **/* markers (for ATS-friendly output)."""
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", value or "")
    return re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"\1", s)


def bullet_lines(value):
    lines = []
    for line in (value or "").split("\n"):
        line = _BULLET_RE.sub("", line).strip()
        if line:
            lines.append(line)
    return lines


def fmt_month(value):
    if not value or not re.match(r"^\d{4}-\d{2}$", value):
        return ""
    year, month = value.split("-")
    return f"{_MONTHS[int(month) - 1]} {year}"


def date_range(entry):
    start = fmt_month(entry.get("start_date"))
    end = "Present" if entry.get("is_current") else fmt_month(entry.get("end_date"))
    if start and end:
        return f"{start} \u2013 {end}"
    return start or end


def short_url(url):
    url = re.sub(r"^https?://(www\.)?", "", url or "")
    return url.rstrip("/")


def contacts(personal):
    """List of (kind, text, href) tuples for the contact line of a resume."""
    items = []
    if personal.get("email"):
        items.append(("email", personal["email"], "mailto:" + personal["email"]))
    if personal.get("phone"):
        items.append(("phone", personal["phone"], "tel:" + re.sub(r"[^0-9+]", "", personal["phone"])))
    if personal.get("location"):
        items.append(("location", personal["location"], ""))
    for key, label in (("linkedin", "LinkedIn"), ("github", "GitHub"), ("portfolio", "Portfolio")):
        if personal.get(key):
            items.append((key, short_url(personal[key]), personal[key]))
    return items


def format_dt(value):
    if isinstance(value, datetime):
        return value.strftime("%d %b %Y, %H:%M") + " UTC"
    return ""


def any_skills(skills):
    return any(skills.values()) if isinstance(skills, dict) else False


def split_csv(value):
    return [p.strip() for p in (value or "").split(",") if p.strip()]


def is_safe_redirect_url(target):
    if not target:
        return False
    ref = urlparse(request.host_url)
    test = urlparse(urljoin(request.host_url, target))
    return test.scheme in ("http", "https") and ref.netloc == test.netloc and target.startswith("/") \
        and not target.startswith("//") and "\\" not in target


def register_filters(app):
    app.add_template_filter(rich_text, "rich")
    app.add_template_filter(plain_text, "plain")
    app.add_template_filter(bullet_lines, "bullets")
    app.add_template_filter(fmt_month, "fmt_month")
    app.add_template_filter(date_range, "date_range")
    app.add_template_filter(short_url, "short_url")
    app.add_template_filter(contacts, "contacts")
    app.add_template_filter(format_dt, "dt")
    app.add_template_filter(split_csv, "csv")
    app.add_template_filter(any_skills, "any_skills")
