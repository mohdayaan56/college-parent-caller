"""Render CSV person names with one voice in each chosen call language."""

import csv
from functools import lru_cache
from pathlib import Path
import re

from app.config import ROOT, settings

_ENGLISH = re.compile(r"[A-Za-z]+(?:[ \t.'’\-]+[A-Za-z]+)*")
_WORDS = re.compile(r"[A-Za-z]+|[^A-Za-z]+")
_MODEL = ROOT / 'runtime/deployment/indicxlit/indicxlit_ct2_fp32'
_FIELDS = ('student_name', 'parent_name', 'mentor_name', 'teacher_name')
_LETTERS = {
    'hi': 'ए बी सी डी ई एफ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई जेड'.split(),
    'kn': 'ಎ ಬಿ ಸಿ ಡಿ ಇ ಎಫ್ ಜಿ ಎಚ್ ಐ ಜೆ ಕೆ ಎಲ್ ಎಂ ಎನ್ ಒ ಪಿ ಕ್ಯೂ ಆರ್ ಎಸ್ ಟಿ ಯು ವಿ ಡಬ್ಲ್ಯೂ ಎಕ್ಸ್ ವೈ ಜೆಡ್'.split(),
}


def english_name_segments(text: str, language: str):
    """Keep non-name Latin terms speakable in Hindi and Kannada replies."""
    if language not in {'hi', 'kn'}:
        return None
    segments, offset = [], 0
    for match in _ENGLISH.finditer(text):
        if match.start() > offset:
            segments.append((text[offset:match.start()], language))
        segments.append((match.group(), 'en'))
        offset = match.end()
    if not segments:
        return None
    if offset < len(text):
        segments.append((text[offset:], language))
    return segments


@lru_cache(maxsize=4)
def _names_for_versions(versions):
    names = set()
    for filename, _mtime, _size in versions:
        path = Path(filename)
        if not path.is_file():
            continue
        with path.open(encoding='utf-8-sig', newline='') as stream:
            for row in csv.DictReader(stream):
                names.update(str(row.get(field) or '').strip() for field in _FIELDS)
    return sorted((name for name in names if name), key=len, reverse=True)


def person_names():
    paths = (settings.csv_path, ROOT / 'data/faculty_students_template.csv')
    versions = []
    for path in paths:
        path = Path(path)
        try:
            stat = path.stat()
            versions.append((str(path), stat.st_mtime_ns, stat.st_size))
        except OSError:
            versions.append((str(path), 0, 0))
    return _names_for_versions(tuple(versions))


@lru_cache(maxsize=1)
def _translator():
    if not (_MODEL / 'model.bin').is_file():
        raise RuntimeError('Offline IndicXlit model is missing. Run scripts/Install-NameTransliteration.ps1 before preparing calls.')
    import ctranslate2
    return ctranslate2.Translator(str(_MODEL), device='cpu', inter_threads=1, intra_threads=2)


@lru_cache(maxsize=2048)
def native_name(name: str, language: str) -> str:
    """Transliterate each CSV name word; leave the original CSV untouched."""
    if language == 'en':
        return name
    if language not in {'hi', 'kn'}:
        raise ValueError('Unsupported name language')
    rendered = []
    for token in _WORDS.findall(name):
        if not token.isascii() or not token.isalpha():
            rendered.append(token)
        elif len(token) == 1 and token.isupper():
            rendered.append(_LETTERS[language][ord(token) - 65])
        else:
            source = ['__' + language + '__', *token.lower()]
            result = _translator().translate_batch([source], beam_size=4)[0]
            spoken = ''.join(result.hypotheses[0])
            if not spoken or re.search(r'[A-Za-z]', spoken):
                raise RuntimeError(f'IndicXlit could not transliterate a CSV name for {language}')
            rendered.append(spoken)
    return ''.join(rendered)


def person_name_segments(text: str, language: str):
    names = person_names()
    if not names:
        return None
    pattern = re.compile(r'(?<![A-Za-z])(?:' + '|'.join(re.escape(name) for name in names) + r')(?![A-Za-z])', re.I)
    segments, offset = [], 0
    for match in pattern.finditer(text):
        if match.start() > offset:
            segments.append((text[offset:match.start()], language, None))
        segments.append((native_name(match.group(), language), language, 1.03))
        offset = match.end()
    if not segments:
        return None
    if offset < len(text):
        segments.append((text[offset:], language, None))
    return segments
