"""Make three short identity samples using the first faculty CSV row; no call placed."""
import argparse
import csv
from pathlib import Path
import wave

from app.config import ROOT, settings
from app.scripted_ivr import TEXT
from app.tts import synthesize, write_ulaw_or_pcm8k


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--languages', nargs='+', choices=('en', 'hi', 'kn'), default=('en', 'hi', 'kn'))
    args = parser.parse_args()
    if settings.tts_engine != 'sarvam' or not settings.sarvam_api_key:
        raise RuntimeError('Enable Sarvam TTS and save its API key first.')
    with (ROOT / 'data/faculty_students_template.csv').open(encoding='utf-8-sig', newline='') as stream:
        row = next(csv.DictReader(stream))
    output = ROOT / 'runtime/deployment/sarvam-samples'
    output.mkdir(parents=True, exist_ok=True)
    for language in args.languages:
        name = row.get(f'student_name_{language}') or row['student_name']
        prompt = TEXT[language]['identity'].format(students=name)
        high_quality = synthesize(prompt, output / f'identity-{language}-16k.wav', language)
        phone = write_ulaw_or_pcm8k(high_quality, output / f'identity-{language}-phone.wav')
        with wave.open(str(phone), 'rb') as wav:
            print(f'{language}: {wav.getframerate()} Hz, {wav.getnframes()/wav.getframerate():.2f}s, {phone}', flush=True)


if __name__ == '__main__':
    main()
