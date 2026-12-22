"""HTML rendering and PDF generation (WeasyPrint)."""
import re
import unicodedata

from flask import render_template

from .catalog import DEFAULT_TEMPLATE, TEMPLATES


class PDFUnavailableError(RuntimeError):
    """WeasyPrint (or its native Pango/GTK libraries) could not be loaded."""


def render_resume_html(data, template_key=None, preview=False):
    key = template_key if template_key in TEMPLATES else data.get("template", DEFAULT_TEMPLATE)
    if key not in TEMPLATES:
        key = DEFAULT_TEMPLATE
    return render_template(f"resume_templates/{TEMPLATES[key]['file']}", r=data, preview=preview)


def generate_pdf(data, template_key=None):
    """Return the resume as PDF bytes (A4, selectable text)."""
    try:
        from weasyprint import HTML
    except (ImportError, OSError) as exc:  # missing native libraries on Windows are OSError
        raise PDFUnavailableError(str(exc)) from exc
    html = render_resume_html(data, template_key, preview=False)
    return HTML(string=html).write_pdf()


def pdf_filename(data):
    name = (data.get("personal") or {}).get("full_name") or data.get("title") or "resume"
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_") or "resume"
    return f"{name[:60]}_Resume.pdf"
