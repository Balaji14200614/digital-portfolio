"""Fictional sample content used by "Start with sample content" and seed_data.py."""
import copy

SAMPLE = {
    "personal": {
        "full_name": "Alex Morgan",
        "job_title": "Python Backend Developer",
        "email": "alex.morgan@example.com",
        "phone": "+1 555 010 4477",
        "location": "Austin, TX",
        "linkedin": "https://www.linkedin.com/in/alex-morgan-example",
        "github": "https://github.com/alex-morgan-example",
        "portfolio": "https://alexmorgan.example.com",
    },
    "summary": (
        "Backend developer with 4+ years of experience building **REST APIs**, data pipelines and "
        "internal tools in Python. Comfortable across the stack, with a focus on clean architecture, "
        "automated testing and measurable performance wins. Enjoys mentoring junior engineers."
    ),
    "experience": [
        {
            "company": "BrightPath Software", "role": "Backend Developer", "location": "Austin, TX",
            "start_date": "2022-03", "end_date": "", "is_current": True,
            "responsibilities": (
                "Designed and shipped 25+ **FastAPI** endpoints serving 120k requests per day.\n"
                "Cut average report generation time from 14s to 3s by moving heavy queries to materialised views.\n"
                "Introduced pytest-based CI with 90% coverage on core services.\n"
                "Mentored two junior developers through code reviews and pairing."
            ),
        },
        {
            "company": "Northwind Analytics", "role": "Junior Python Developer", "location": "Remote",
            "start_date": "2020-06", "end_date": "2022-02", "is_current": False,
            "responsibilities": (
                "Built ETL jobs in Python and SQLAlchemy that loaded 2M rows nightly.\n"
                "Developed Flask dashboards used daily by the operations team.\n"
                "Automated manual reporting, saving roughly 10 hours of work per week."
            ),
        },
    ],
    "education": [
        {"institution": "University of Texas at Austin", "degree": "B.S. in Computer Science",
         "department": "Department of Computer Science", "graduation_year": "2020", "grade": "CGPA 3.7 / 4.0"},
        {"institution": "Westlake High School", "degree": "High School Diploma",
         "department": "Science Stream", "graduation_year": "2016", "grade": "94%"},
    ],
    "skills": {
        "technical": ["REST API design", "Microservices", "Unit testing", "CI/CD"],
        "programming": ["Python", "SQL", "JavaScript"],
        "frameworks": ["FastAPI", "Flask", "SQLAlchemy", "React"],
        "databases": ["PostgreSQL", "MySQL", "SQLite", "Redis"],
        "tools": ["Git", "Docker", "GitHub Actions", "Linux"],
    },
    "projects": [
        {"title": "TaskFlow API", "technologies": "FastAPI, PostgreSQL, Docker",
         "description": "Multi-tenant task management API with JWT auth, role-based access and an OpenAPI spec.\nDeployed with Docker Compose and automated tests on every push.",
         "url": "https://github.com/alex-morgan-example/taskflow"},
        {"title": "Insight Dashboard", "technologies": "Flask, SQLAlchemy, Chart.js",
         "description": "Analytics dashboard that visualises sales KPIs with scheduled data refresh.",
         "url": ""},
        {"title": "LLM Notes Assistant", "technologies": "Python, LLM APIs, React",
         "description": "Note-taking app that summarises meetings and extracts action items using an LLM integration.",
         "url": "https://alexmorgan.example.com/notes"},
    ],
    "certifications": [
        {"name": "PCAP: Certified Associate in Python Programming", "issuer": "Python Institute", "year": "2021"},
        {"name": "AWS Certified Cloud Practitioner", "issuer": "Amazon Web Services", "year": "2023"},
    ],
    "languages": [
        {"name": "English", "proficiency": "Native"},
        {"name": "Spanish", "proficiency": "Intermediate"},
    ],
    "achievements": [
        {"text": "Employee of the Quarter, BrightPath Software (Q3 2023)"},
        {"text": "Winner, Austin Hack Night 2022 - best developer tool"},
        {"text": "Speaker at PyTexas Meetup on testing FastAPI services"},
    ],
    "interests": "Open-source contributions, chess, trail running, technical writing",
}


def sample_content():
    """Return a deep copy so callers can modify it freely."""
    return copy.deepcopy(SAMPLE)
