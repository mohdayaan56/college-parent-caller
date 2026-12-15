"""Validate faculty uploads completely before atomically replacing the active CSV."""
import csv
import io
import os
from pathlib import Path
import shutil
import threading
from datetime import datetime
from uuid import uuid4

from app.csv_store import CsvError, load_students
from app.config import settings
from app.phone import digits_only
from app.speech_segments import native_name

MAX_BYTES = 1024 * 1024
MAX_STUDENTS = 15
_upload_lock = threading.Lock()
FACULTY_COLUMNS = {'attendance_percentage', 'sap_date', 'mentor_name', 'mentor_phone'}
NATIVE_FIELDS = {
    'parent_name': 'parent_name',
    'student_name': 'student_name',
    'mentor_name': 'mentor_name',
    'sap_venue': 'sap_venue',
    'sap_time': 'sap_time',
}


def _add_native_columns(text: str) -> str:
    """Fill native-script text once at upload; retain English and manual overrides."""
    reader = csv.DictReader(io.StringIO(text))
    fields = list(reader.fieldnames or [])
    rows = list(reader)
    for source, target in NATIVE_FIELDS.items():
        if source not in fields:
            continue
        for language in ('hi', 'kn'):
            column = f'{target}_{language}'
            if column not in fields:
                fields.append(column)
            for row in rows:
                original = (row.get(source) or
                            (row.get('teacher_name') if source == 'mentor_name' else '') or '').strip()
                if original and not (row.get(column) or '').strip():
                    try:
                        row[column] = native_name(original, language)
                    except (RuntimeError, ImportError, OSError) as exc:
                        raise CsvError(f'Could not transliterate {source} into {language}; '
                                       'install the local name model before uploading') from exc
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def install_csv(data: bytes, destination: Path, date_format: str = 'iso') -> dict:
    if len(data) > MAX_BYTES:
        raise CsvError('CSV must be at most 1 MiB')
    try:
        text = data.decode('utf-8-sig')
    except UnicodeError as exc:
        raise CsvError('Save the file as CSV UTF-8') from exc
    if date_format not in {'iso', 'day_first', 'month_first'}:
        raise CsvError('Choose iso, day_first or month_first for the SAP date format')
    if date_format != 'iso':
        reader = csv.DictReader(io.StringIO(text))
        fields, rows = reader.fieldnames, list(reader)
        if fields and 'sap_date' in fields:
            for index, row in enumerate(rows, 2):
                value = (row.get('sap_date') or '').strip()
                if value:
                    try:
                        pattern = '%d/%m/%Y' if date_format == 'day_first' else '%m/%d/%Y'
                        row['sap_date'] = datetime.strptime(value, pattern).date().isoformat()
                    except ValueError as exc:
                        raise CsvError(f'SAP date does not match the selected format on CSV line {index}') from exc
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=fields)
            writer.writeheader()
            try:
                writer.writerows(rows)
            except ValueError as exc:
                raise CsvError('CSV contains extra values beyond its column headers') from exc
            text = output.getvalue()
    headers = csv.DictReader(io.StringIO(text)).fieldnames or []
    if not FACULTY_COLUMNS.issubset(headers):
        raise CsvError('Missing faculty columns: ' + ', '.join(sorted(FACULTY_COLUMNS - set(headers))))
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    staged = destination.parent / f'.upload-{uuid4().hex}.csv'
    with _upload_lock:
        try:
            staged.write_text(text, encoding='utf-8', newline='')
            records = load_students(staged)
            if not 1 <= len(records) <= MAX_STUDENTS:
                raise CsvError('Upload 1 to 15 student rows; a normal faculty batch is 10 to 15')
            ids, parents, warnings = set(), {}, []
            for row in records:
                if row.student_id in ids:
                    raise CsvError(f'Duplicate student_id: {row.student_id}')
                ids.add(row.student_id)
                phone = digits_only(row.parent_phone)
                if not 10 <= len(phone) <= 15:
                    raise CsvError(f'Invalid parent_phone for {row.student_id}')
                if (not settings.scripted_ivr_enabled and phone in parents
                        and parents[phone] != row.parent_name.casefold()):
                    raise CsvError(f'One phone has different parent names: {row.student_id}')
                parents[phone] = row.parent_name.casefold()
                if row.mentor_phone and not 10 <= len(digits_only(row.mentor_phone)) <= 15:
                    raise CsvError(f'Invalid mentor_phone for {row.student_id}')
                missing = [field for field in FACULTY_COLUMNS if getattr(row, field) in (None, '')]
                if missing:
                    warnings.append({'student_id': row.student_id, 'missing': sorted(missing)})
            staged.write_text(_add_native_columns(text), encoding='utf-8', newline='')
            load_students(staged)
            if destination.exists():
                shutil.copy2(destination, destination.parent / f'students-before-upload-{uuid4().hex}.csv')
            os.replace(staged, destination)
            return {'students': len(records), 'parent_calls': len(records) if settings.scripted_ivr_enabled else len(parents), 'warnings': warnings,
                    'message': 'CSV validated and saved. No calls placed.'}
        finally:
            staged.unlink(missing_ok=True)
