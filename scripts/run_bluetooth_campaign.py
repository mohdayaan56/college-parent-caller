"""Validate a faculty CSV and queue one Bluetooth cellular call after another."""

import argparse
import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from app.campaign import import_campaign, preview, run_campaign
from app.config import settings
from app.faculty_csv import install_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, default=settings.csv_path)
    parser.add_argument('--date-format', choices=('iso', 'day_first', 'month_first'), default='iso')
    parser.add_argument('--execute', action='store_true', help='Place real calls through the paired SIM')
    parser.add_argument('--limit', type=int, default=15)
    parser.add_argument('--wait-seconds', type=int, default=600)
    args = parser.parse_args()
    if args.limit < 1 or args.wait_seconds < 60:
        parser.error('Use a positive limit and at least 60 wait-seconds')
    if args.execute and (not settings.scripted_ivr_enabled or settings.outbound_channel_driver != 'mobile'):
        parser.error('The caller must be in scripted Bluetooth mobile mode')
    if args.execute and settings.tts_engine != 'sarvam':
        from app.speech_segments import native_name
        # Fail before importing or dialing if the installed name model is unavailable.
        native_name('Ayaan', 'hi')
        native_name('Ayaan', 'kn')
    source = args.csv.resolve(strict=True)
    with TemporaryDirectory(prefix='faculty-preview-', dir=settings.csv_path.parent) as temporary:
        staged = Path(temporary) / 'students.csv'
        upload = install_csv(source.read_bytes(), staged, args.date_format)
        checked = preview(staged)
        print(json.dumps({'source': str(source), 'faculty': upload, 'preview': checked}, indent=2))
        if not args.execute:
            print('Preview only. No call placed.')
            return
        campaign_id = import_campaign(staged, f'faculty-{source.stem}')
    print(json.dumps({'campaign_id': campaign_id, 'mode': 'one call at a time'}, indent=2), flush=True)
    print(json.dumps(asyncio.run(run_campaign(campaign_id, args.limit, args.wait_seconds)), indent=2))


if __name__ == '__main__':
    main()
