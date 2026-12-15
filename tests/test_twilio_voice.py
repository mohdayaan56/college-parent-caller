"""Twilio webhook and DTMF integration without contacting Twilio."""

import base64
import hashlib
import hmac
import tempfile
import unittest
import wave
from pathlib import Path
from urllib.parse import urlsplit
from unittest.mock import patch
from xml.etree import ElementTree as ET

from fastapi.testclient import TestClient

from app.conversation import CallState, create_session
from app.main import app
from app.twilio_voice import _pending
from tests.test_scripted_ivr import demo_record


ACCOUNT_SID = 'AC' + '1' * 32
AUTH_TOKEN = 'test-auth-token'
CALL_SID = 'CA' + '2' * 32
PUBLIC_BASE = 'https://college.example'


def signed_post(client, path, fields, signature_override=None):
    url = PUBLIC_BASE + path
    signed = url + ''.join(key + value for key, value in sorted(fields.items()))
    signature = base64.b64encode(hmac.new(AUTH_TOKEN.encode(), signed.encode(), hashlib.sha1).digest()).decode()
    return client.post(path, data=fields,
                       headers={'X-Twilio-Signature': signature_override or signature})


class TwilioVoiceTests(unittest.TestCase):
    def test_three_languages_keypad_menu_and_replay_are_signed_and_stateful(self):
        row = demo_record()
        fields = {'AccountSid': ACCOUNT_SID, 'CallSid': CALL_SID,
                  'To': row.parent_phone, 'From': '+19995550150'}
        with tempfile.TemporaryDirectory() as directory:
            wav_path = Path(directory) / 'prepared.wav'
            with wave.open(str(wav_path), 'wb') as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(8000)
                audio.writeframes(bytes(3200))

            sessions = []
            def session_for(phone):
                session = create_session(phone, records=[row])
                sessions.append(session)
                return session

            with (patch('app.twilio_voice.create_session', side_effect=session_for),
                  patch('app.twilio_voice.call_audio_status', return_value={'ready': True}),
                  patch('app.twilio_voice.cache_path', return_value=wav_path),
                  TestClient(app) as client):
                for key, language in [('1', 'en'), ('2', 'kn'), ('3', 'hi')]:
                    arm = client.post('/twilio/arm', json={
                        'phone': row.parent_phone, 'account_sid': ACCOUNT_SID,
                        'auth_token': AUTH_TOKEN, 'public_base': PUBLIC_BASE})
                    self.assertEqual(arm.status_code, 200)
                    token = arm.json()['token']
                    answer_path = urlsplit(arm.json()['url']).path
                    self.assertEqual(signed_post(client, answer_path, fields, 'forged').status_code, 403)
                    answer = signed_post(client, answer_path, fields)
                    self.assertEqual(answer.status_code, 200)
                    root = ET.fromstring(answer.text)
                    self.assertEqual(root.tag, 'Response')
                    self.assertEqual(root.find('Gather').attrib['input'], 'dtmf')
                    self.assertEqual(root.find('Gather').attrib['numDigits'], '1')
                    audio_url = root.find('Gather/Play').text
                    self.assertEqual(client.get(urlsplit(audio_url).path).status_code, 200)

                    def turn(step, digit):
                        path = f'/twilio/turn/{token}?step={step}'
                        payload = {**fields, 'Digits': digit}
                        result = signed_post(client, path, payload)
                        self.assertEqual(result.status_code, 200)
                        return result.text

                    turn(1, key)
                    self.assertEqual(sessions[-1].language, language)
                    self.assertEqual(sessions[-1].state, CallState.AWAITING_NAME)
                    menu = turn(2, '1')
                    self.assertEqual(sessions[-1].state, CallState.AWAITING_OPTION)
                    self.assertEqual(turn(2, '1'), menu)  # Twilio webhook retry.
                    self.assertEqual(sessions[-1].state, CallState.AWAITING_OPTION)
                    turn(3, '1')
                    self.assertEqual(sessions[-1].state, CallState.AWAITING_REPLAY)
                    self.assertIn(str(row.total), sessions[-1].last_answer_reply)
                    final = turn(4, '2')
                    self.assertIsNotNone(ET.fromstring(final).find('Hangup'))
                    self.assertIsNone(ET.fromstring(final).find('Gather'))
                    _pending.pop(token, None)

    def test_wrong_destination_is_rejected_before_any_audio(self):
        row = demo_record()
        with (patch('app.twilio_voice.create_session', side_effect=lambda phone: create_session(phone, records=[row])),
              patch('app.twilio_voice.call_audio_status', return_value={'ready': True}),
              TestClient(app) as client):
            token = client.post('/twilio/arm', json={
                'phone': row.parent_phone, 'account_sid': ACCOUNT_SID,
                'auth_token': AUTH_TOKEN, 'public_base': PUBLIC_BASE}).json()['token']
            fields = {'AccountSid': ACCOUNT_SID, 'CallSid': CALL_SID,
                      'To': '+919999999999', 'From': '+19995550150'}
            response = signed_post(client, f'/twilio/answer/{token}', fields)
            self.assertEqual(response.status_code, 403)
            _pending.pop(token, None)
