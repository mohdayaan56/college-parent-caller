"""Serve the same checked-in fictional CSV that faculty can edit locally."""
from app.config import ROOT


def template_csv():
    return (ROOT / 'data/faculty_students_template.csv').read_bytes().decode('utf-8-sig')