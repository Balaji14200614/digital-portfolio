"""Static catalogue: templates and skill categories."""

# (key, label)
SKILL_CATEGORIES = [
    ("technical", "Technical Skills"),
    ("programming", "Programming Languages"),
    ("frameworks", "Frameworks"),
    ("databases", "Databases"),
    ("tools", "Tools"),
]
SKILL_KEYS = [k for k, _ in SKILL_CATEGORIES]
SKILL_LABELS = dict(SKILL_CATEGORIES)

PROFICIENCY_LEVELS = ["Native", "Fluent", "Advanced", "Intermediate", "Basic"]

DEFAULT_TEMPLATE = "classic"

TEMPLATES = {
    "classic": {
        "name": "Classic Professional",
        "file": "classic.html",
        "description": "Traditional serif layout with centred header and ruled section headings.",
        "icon": "bi-file-earmark-text",
    },
    "modern": {
        "name": "Modern Minimalist",
        "file": "modern.html",
        "description": "Airy sans-serif design with an accent colour and a dated left rail.",
        "icon": "bi-layout-text-sidebar-reverse",
    },
    "ats": {
        "name": "ATS-Friendly",
        "file": "ats.html",
        "description": "Plain single-column layout with standard headings for applicant tracking systems.",
        "icon": "bi-robot",
    },
    "two_column": {
        "name": "Two-Column Professional",
        "file": "two_column.html",
        "description": "Dark sidebar for contact, skills and languages; main column for experience.",
        "icon": "bi-layout-sidebar",
    },
    "developer": {
        "name": "Software Developer",
        "file": "developer.html",
        "description": "Skills and projects first, with code-style accents and technology tags.",
        "icon": "bi-code-slash",
    },
}


def template_choices():
    return [(k, v["name"]) for k, v in TEMPLATES.items()]
