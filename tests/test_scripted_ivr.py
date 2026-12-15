import asyncio
from dataclasses import replace
import io
from pathlib import Path
import csv
import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.config import settings
from app.conversation import CallState, new_session
from app.csv_store import CsvError, load_students
from app.faculty_csv import install_csv
from app.faculty_template import template_csv
from app.scripted_ivr import ScriptedCallSession, LANGUAGE_KEYS, audio_plan, language_menu
from app.main import app
from tests.support import FIXTURE_CSV, scratch_dir


def demo_record():
    return replace(load_students(FIXTURE_CSV)[0], attendance_percentage=87.5,
                   sap_date='2099-11-10', sap_time='10 AM', sap_venue='Seminar hall',
                   mentor_name='Demo Mentor', mentor_phone='+19995550199')


class ScriptedIvrTests(unittest.TestCase):
    def session(self):
        row = demo_record()
        session = ScriptedCallSession(expected_phone=row.parent_phone, records=[row])
        session.greeting()
        return session

    def test_nine_language_topic_routes_replay_and_exit_without_model(self):
        with patch('app.llm._chat_json', side_effect=AssertionError('No model allowed')):
            for digit, language in LANGUAGE_KEYS.items():
                for topic in ('1', '2', '3'):
                    with self.subTest(language=language, topic=topic):
                        session = self.session()
                        identity = session.handle_text(digit)
                        self.assertEqual(session.language, language)
                        self.assertFalse(identity.verified)
                        self.assertEqual(identity.state, CallState.AWAITING_NAME)
                        self.assertNotIn('87.5', identity.reply)
                        self.assertTrue(session.handle_text('1').verified)
                        turn = session.handle_text(topic)
                        self.assertEqual(turn.state, CallState.AWAITING_REPLAY)
                        self.assertFalse(session.last_llm_used)
                        if topic == '1':
                            for score in demo_record().marks.values():
                                self.assertIn(str(score), turn.reply)
                            self.assertIn(str(demo_record().total), turn.reply)
                            self.assertNotIn('87.5', turn.reply)
                        elif topic == '2':
                            self.assertIn('87.5', turn.reply)
                            self.assertNotIn('2099', turn.reply)
                        else:
                            self.assertIn('2099', turn.reply)
                            self.assertIn('Seminar hall', turn.reply)
                            self.assertNotIn('87.5', turn.reply)
                        self.assertEqual(session.handle_text('1').reply, turn.reply)
                        goodbye = session.handle_text('2')
                        self.assertTrue(goodbye.hangup)
                        self.assertIn('Demo Mentor', goodbye.reply)
                        self.assertIn('+19995550199', goodbye.reply)

    def test_return_to_main_menu_in_every_language(self):
        menu_words = {'en': ('Press 1', 'Press 2', 'Press 3'),
                      'kn': ('1 ಒತ್ತಿ', '2 ಒತ್ತಿ', '3 ಒತ್ತಿ'),
                      'hi': ('1 दबाइए', '2 दबाइए', '3 दबाइए')}
        for digit, language in LANGUAGE_KEYS.items():
            with self.subTest(language=language):
                session = self.session()
                session.handle_text(digit)
                menu = session.handle_text('1')
                self.assertEqual(menu.state, CallState.AWAITING_OPTION)
                for word in menu_words[language]:
                    self.assertIn(word, menu.reply)
                first = session.handle_text('1')
                self.assertEqual(first.state, CallState.AWAITING_REPLAY)
                self.assertIn('3', first.reply)
                returned = session.handle_text('3')
                self.assertEqual(returned.state, CallState.AWAITING_OPTION)
                self.assertEqual(returned.reply, menu.reply)
                second = session.handle_text('2')
                self.assertEqual(second.state, CallState.AWAITING_REPLAY)
                self.assertIn('87.5', second.reply)
                self.assertTrue(session.handle_text('2').hangup)

    def test_duplicate_digit_cannot_skip_main_menu(self):
        from app import ari
        channel = 'scripted-duplicate'
        ari._language_digits[channel] = asyncio.Queue(maxsize=1)
        ari._scripted_channels.add(channel)
        try:
            with patch.object(ari, 'monotonic', return_value=100.0):
                ari._receive_language_digit(channel, '1')
            self.assertEqual(ari._language_digits[channel].get_nowait(), '1')
            with patch.object(ari, 'monotonic', return_value=100.2):
                ari._receive_language_digit(channel, '1')
            self.assertTrue(ari._language_digits[channel].empty())
            with patch.object(ari, 'monotonic', return_value=100.9):
                ari._receive_language_digit(channel, '1')
            self.assertEqual(ari._language_digits[channel].get_nowait(), '1')
        finally:
            ari._scripted_channels.discard(channel)
            ari._language_digits.pop(channel, None)
            ari._recent_scripted_digits.pop(channel, None)

    def test_main_menu_finishes_playing_when_digit_arrives_early(self):
        from app import ari
        async def exercise():
            channel = 'full-menu-test'
            ari._language_digits[channel] = asyncio.Queue(maxsize=1)
            started, release = asyncio.Event(), asyncio.Event()
            async def play():
                started.set()
                await release.wait()
            try:
                menu = asyncio.create_task(ari._play_keypad_menu(
                    channel, play(), interrupt_on_digit=False))
                await started.wait()
                ari._language_digits[channel].put_nowait('1')
                await asyncio.sleep(0.01)
                self.assertFalse(menu.done())
                release.set()
                capture = await menu
                self.assertEqual((await capture)[1], '1')
            finally:
                ari._language_digits.pop(channel, None)
        asyncio.run(exercise())

    def test_wrong_parent_gets_no_marks_and_no_mentor_contact(self):
        session = self.session()
        session.handle_text('1')
        result = session.handle_text('2')
        self.assertTrue(result.hangup)
        self.assertFalse(result.verified)
        self.assertNotIn('Demo Mentor', result.reply)
        self.assertNotIn(str(demo_record().total), result.reply)

    def test_speech_does_not_advance_and_invalid_keys_or_timeout_terminate(self):
        for utterance in ('English', 'yes', '0', '#', ''):
            session = self.session()
            for attempt in range(3):
                result = session.handle_text(utterance)
                self.assertEqual(result.hangup, attempt == 2)
            self.assertFalse(session.was_verified)

    def test_no_record_never_reaches_menu(self):
        session = ScriptedCallSession(expected_phone='+19995550100', records=[])
        self.assertTrue(session.greeting().hangup)

    def test_missing_or_past_sap_and_attendance_not_invented(self):
        for sap in ('', '2001-01-01'):
            session = ScriptedCallSession(expected_phone='unused', records=[replace(demo_record(),
                attendance_percentage=None, sap_date=sap, mentor_name='', mentor_phone='', teacher_name='', teacher_phone='')])
            session.greeting()
            session.handle_text('1')
            session.handle_text('1')
            self.assertIn('not been uploaded', session.announcement('2'))
            self.assertIn('not been uploaded', session.announcement('3'))
            self.assertNotIn('2001', session.announcement('3'))
            self.assertIn('college office', session.finish().reply)

    def test_shared_phone_only_same_parent_and_native_student_name(self):
        row = demo_record()
        for parent, allowed in ((row.parent_name, True), ('Different parent', False)):
            second = replace(row, student_id='sibling', student_name='Second Student', parent_name=parent)
            session = ScriptedCallSession(expected_phone=row.parent_phone, records=[row, second])
            turn = session.greeting()
            self.assertEqual(turn.hangup, not allowed)
            if allowed:
                self.assertIn('Second Student', session.handle_text('1').reply)
        row = replace(row, student_name_kn='ಮೊಹಮ್ಮದ್ ಅಯಾನ್')
        session = ScriptedCallSession(expected_phone=row.parent_phone, records=[row])
        session.greeting()
        reply = session.handle_text('2').reply
        self.assertIn(row.student_name_kn, reply)
        self.assertNotIn(row.student_name, reply)

    def test_native_csv_fields_are_spoken_without_becoming_subjects(self):
        row = replace(demo_record(), student_name_hi='मोहम्मद अयान',
                      student_name_kn='ಮೊಹಮ್ಮದ್ ಅಯಾನ್', mentor_name_hi='प्रोफेसर माया',
                      mentor_name_kn='ಪ್ರೊಫೆಸರ್ ಮಾಯಾ', sap_venue_hi='सेमिनार हॉल',
                      sap_venue_kn='ಸೆಮಿನಾರ್ ಹಾಲ್', sap_time_hi='सुबह दस बजे',
                      sap_time_kn='ಬೆಳಿಗ್ಗೆ ಹತ್ತು ಗಂಟೆಗೆ')
        for digit, language, student, mentor, venue, time in (
            ('3', 'hi', row.student_name_hi, row.mentor_name_hi, row.sap_venue_hi, row.sap_time_hi),
            ('2', 'kn', row.student_name_kn, row.mentor_name_kn, row.sap_venue_kn, row.sap_time_kn),
        ):
            with self.subTest(language=language):
                session = ScriptedCallSession(expected_phone=row.parent_phone, records=[row])
                session.greeting()
                self.assertIn(student, session.handle_text(digit).reply)
                session.handle_text('1')
                self.assertIn(venue, session.announcement('3'))
                self.assertIn(time, session.announcement('3'))
                self.assertIn(mentor, session.finish().reply)
                self.assertEqual(len(row.marks), 4)

    def test_factory_uses_new_mode_and_preparation_covers_every_reachable_prompt(self):
        with patch.object(settings, 'scripted_ivr_enabled', True):
            self.assertIsInstance(new_session('unused', records=[demo_record()]), ScriptedCallSession)
        plan = set(audio_plan(self.session()))
        for digit, language in LANGUAGE_KEYS.items():
            for topic in ('1', '2', '3'):
                for finish in ('1', '2', '3'):
                    session = self.session()
                    self.assertIn((language_menu(), 'en'), plan)
                    for key in (digit, '1', topic, finish):
                        result = session.handle_text(key)
                        self.assertIn((result.reply, session.language), plan)
        from app.language import menu_segments
        segments = menu_segments(language_menu(), settings.college_name)
        self.assertEqual([lang for _, lang in segments], ['en', 'en', 'kn', 'hi'])

    def test_sarvam_prepares_retry_and_timeout_paths_before_dialing(self):
        with patch.object(settings, 'tts_engine', 'sarvam'):
            plan = set(audio_plan(self.session()))
        self.assertIn((language_menu(), 'en'), plan)
        for digit, language in LANGUAGE_KEYS.items():
            session = self.session()
            self.assertIn((session.handle_text(digit).reply, language), plan)
            self.assertIn((session.handle_text('1').reply, language), plan)
            for topic in ('1', '2', '3'):
                call = self.session()
                call.handle_text(digit)
                call.handle_text('1')
                self.assertIn((call.handle_text(topic).reply, language), plan)
        self.assertIn((self.session().text('timeout') + ' ' + language_menu(), 'en'), plan)
        self.assertGreater(len(plan), 40)

    def test_pbx_loop_uses_dtmf_only_at_every_stage_including_invalid_digits(self):
        from app import ari
        async def exercise():
            session = self.session()
            digits = iter(['2', '1', '0', '2', '1', '2'])
            spoken = []
            async def play(channel, text, language, timing):
                spoken.append((text, language))
                self.assertFalse(timing['llm_used'])
                if session.state not in {CallState.ENDED, CallState.DENIED}:
                    ari._receive_ari_digit(channel, next(digits))
            with patch.object(ari, '_answer', AsyncMock()), patch.object(ari, '_hangup', AsyncMock()) as hangup, \
                 patch.object(ari, '_play_reply', play), patch.object(ari, 'StreamingTap', side_effect=AssertionError('No microphone tap')), \
                 patch.object(ari, 'transcribe_file', side_effect=AssertionError('No ASR')):
                await ari.handle_stasis('scripted-test', session)
                hangup.assert_awaited_once_with('scripted-test')
            self.assertEqual(session.language, 'kn')
            self.assertTrue(session.was_verified)
            self.assertEqual(session.state, CallState.ENDED)
            self.assertIn('87.5', spoken[-2][0])
            self.assertNotIn('scripted-test', ari._language_digits)
        asyncio.run(exercise())

    def test_mobile_mode_opens_tone_detector_without_recognizing_or_saving_speech(self):
        from app import ari
        async def exercise():
            tap = AsyncMock()
            with patch.object(settings, 'outbound_channel_driver', 'mobile'), \
                 patch.object(ari, 'StreamingTap', return_value=tap) as factory, \
                 patch.object(ari, '_scripted_turn_loop', AsyncMock()) as run, \
                 patch.object(ari, 'transcribe_file', side_effect=AssertionError('No ASR')):
                await ari.handle_stasis('phone-tone-test', self.session())
                tap.open.assert_awaited_once()
                tap.close.assert_awaited_once()
                tap.collect.assert_not_called()
                run.assert_awaited_once()
                factory.assert_called_once()
        asyncio.run(exercise())


class FacultyUploadTests(unittest.TestCase):
    def setUp(self):
        native = patch('app.faculty_csv.native_name',
                       side_effect=lambda value, language: f'{language}:{value}')
        native.start()
        self.addCleanup(native.stop)
        # Faculty may edit the real template in Excel. Unit tests use synthetic inputs.
        fields = ['parent_name','parent_phone','student_id','student_name','class','section',
                  'maths','science','english','computer','attendance_percentage','sap_date',
                  'sap_time','sap_venue','mentor_name','mentor_phone']
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(fields)
        for i in range(1, 16):
            writer.writerow(['T M Ameeruddin' if i == 1 else f'Demo Parent {i}',
                             f'+199955501{i:02d}', f'demo-{i:03d}', 'Mohammed Ayaan',
                             'Engineering Semester 3','A',85,91,78,88,90,'2099-11-10',
                             '10 AM','Demo hall','Demo Mentor','+19995550199'])
        fixture = out.getvalue()
        for name in (__name__+'.template_csv', 'app.faculty_template.template_csv'):
            patcher = patch(name, return_value=fixture)
            patcher.start()
            self.addCleanup(patcher.stop)

    def mutate(self, **changes):
        rows = list(csv.DictReader(io.StringIO(template_csv())))
        rows[0].update(changes)
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        return out.getvalue().encode('utf-8')

    def test_template_import_all_fifteen_rows_preserves_metadata_and_subjects(self):
        with scratch_dir() as root:
            result = install_csv(template_csv().encode('utf-8'), root / 'students.csv')
            self.assertEqual(result['students'], 15)
            rows = load_students(root / 'students.csv')
            self.assertEqual(len(rows[0].marks), 4)
            self.assertEqual(rows[0].attendance_percentage, 90)
            self.assertEqual(rows[0].mentor_name, 'Demo Mentor')
            self.assertEqual(rows[0].total, 342)
            self.assertEqual(rows[0].parent_name, 'T M Ameeruddin')
            self.assertFalse(any(key.endswith(('_hi', '_kn')) for key in next(csv.DictReader(io.StringIO(template_csv())))))
            self.assertEqual(rows[0].student_name_hi, 'hi:Mohammed Ayaan')
            self.assertEqual(rows[0].student_name_kn, 'kn:Mohammed Ayaan')
            self.assertEqual(rows[0].mentor_name_hi, 'hi:Demo Mentor')
            self.assertEqual(rows[0].sap_venue_kn, 'kn:Demo hall')
            self.assertEqual(rows[0].sap_time_hi, 'hi:10 AM')
            self.assertEqual(rows[0].parent_name_hi, 'hi:T M Ameeruddin')
            self.assertEqual(rows[-1].student_id, 'demo-015')

    def test_upload_preserves_english_and_manual_native_override(self):
        with scratch_dir() as root:
            source = self.mutate().decode('utf-8')
            lines = source.splitlines()
            lines[0] += ',student_name_hi'
            lines[1] += ',मोहम्मद अयान'
            data = ('\n'.join(lines) + '\n').encode('utf-8')
            target = root / 'students.csv'
            install_csv(data, target)
            row = load_students(target)[0]
            self.assertEqual(row.student_name, 'Mohammed Ayaan')
            self.assertEqual(row.student_name_hi, 'मोहम्मद अयान')
            self.assertEqual(row.student_name_kn, 'kn:Mohammed Ayaan')

    def test_transliteration_failure_does_not_replace_active_csv(self):
        with scratch_dir() as root:
            target = root / 'students.csv'
            target.write_text('retained', encoding='utf-8')
            with patch('app.faculty_csv.native_name', side_effect=RuntimeError('model missing')):
                with self.assertRaisesRegex(CsvError, 'Could not transliterate'):
                    install_csv(template_csv().encode('utf-8'), target)
            self.assertEqual(target.read_text(encoding='utf-8'), 'retained')
            self.assertFalse(list(root.glob('.upload-*')))

    def test_bad_upload_does_not_replace_existing_csv(self):
        for changes in ({'attendance_percentage':'101'}, {'attendance_percentage':'NaN'},
                        {'sap_date':'10/11/2026'}, {'sap_date':'20261110'}, {'maths':'150'}, {'student_id':'demo-002'},
                        {'mentor_phone':'12'}, {'parent_name':''}):
            with self.subTest(changes=changes), scratch_dir() as root:
                target = root / 'students.csv'
                target.write_text('retained')
                with self.assertRaises(CsvError):
                    install_csv(self.mutate(**changes), target)
                self.assertEqual(target.read_text(), 'retained')
                self.assertFalse(list(root.glob('.upload-*')))

    def test_missing_fields_warn_without_inventing_details_and_bom_supported(self):
        with scratch_dir() as root:
            result = install_csv(b'\xef\xbb\xbf' + self.mutate(attendance_percentage='', sap_date='', mentor_phone=''), root/'students.csv')
            self.assertEqual(len(result['warnings']), 1)
            self.assertIn('attendance_percentage', result['warnings'][0]['missing'])

    def test_batch_limit_and_zero_attendance(self):
        with scratch_dir() as root:
            template = template_csv()
            extra = template.splitlines()[1] + '\n'
            with self.assertRaises(CsvError):
                install_csv((template + extra).encode('utf-8'), root/'students.csv')
            result = install_csv(self.mutate(attendance_percentage='0'), root/'students.csv')
            self.assertEqual(result['warnings'], [])
            self.assertEqual(load_students(root/'students.csv')[0].attendance_percentage, 0)

    def test_ambiguous_excel_date_requires_explicit_format(self):
        data = template_csv().replace('2099-11-10', '11/10/2026').encode('utf-8')
        with scratch_dir() as root:
            target = root/'students.csv'
            with self.assertRaises(CsvError):
                install_csv(data, target)
            install_csv(data, target, date_format='day_first')
            self.assertEqual(load_students(target)[0].sap_date, '2026-10-11')
            install_csv(data, target, date_format='month_first')
            self.assertEqual(load_students(target)[0].sap_date, '2026-11-10')

    def test_upload_auth_download_and_voice_rejection(self):
        client = TestClient(app)
        with scratch_dir() as root, patch.object(settings, 'csv_path', root/'students.csv'), \
             patch.object(settings, 'admin_api_token', 'faculty-test-token'), \
             patch.object(settings, 'scripted_ivr_enabled', True), \
             patch('app.main.prepare_call_audio') as prepare:
            self.assertEqual(client.post('/faculty/upload', files={'file':('students.csv', template_csv())}).status_code, 401)
            headers = {'X-Admin-Token':'faculty-test-token'}
            self.assertIn('Vidyavardhaka', client.get('/faculty').text)
            self.assertEqual(client.get('/faculty/template', headers=headers).text, template_csv())
            upload = client.post('/faculty/upload', headers=headers, files={'file':('students.csv', template_csv())})
            self.assertEqual(upload.status_code, 200, upload.text)
            self.assertEqual(upload.json()['students'], 15)
            self.assertNotIn('audio_prepared', upload.json())
            prepare.assert_not_called()
            session = client.post('/sessions', headers=headers, json={'student_id':'demo-001'}).json()
            identity = client.post(f"/sessions/{session['session_id']}/turn", headers=headers, json={'text':'2'})
            self.assertEqual(identity.json()['state'], 'awaiting_name')
            with patch('app.main.transcribe_file') as transcribe:
                response = client.post(f"/sessions/{session['session_id']}/audio", headers=headers,
                                       files={'audio':('mic.wav', b'not-audio')})
                self.assertEqual(response.status_code, 409)
                transcribe.assert_not_called()


if __name__ == '__main__':
    unittest.main()
