"""Verify that WeasyPrint and its native libraries work:  python check_pdf.py"""
import config  # noqa: F401  (loads .env so WEASYPRINT_DLL_DIRECTORIES is honoured)

try:
    from weasyprint import HTML
    pdf = HTML(string="<h1>WeasyPrint OK</h1>").write_pdf()
    print(f"OK - WeasyPrint generated a {len(pdf)} byte PDF.")
except Exception as exc:  # noqa: BLE001
    print("WeasyPrint is NOT working:", exc)
    print("See README.md -> 'WeasyPrint on Windows'.")
    raise SystemExit(1)
