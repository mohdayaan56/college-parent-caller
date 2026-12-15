import base64
import io
import unittest
import wave
from unittest.mock import patch

from app.config import settings
from app.tts import synthesize
from tests.support import scratch_dir


def wav_bytes():
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(16000)
        output.writeframes(b'\x01\x00' * 1600)
    return buffer.getvalue()


class SarvamTtsTests(unittest.TestCase):
    def test_three_languages_use_bulbul_and_decode_pcm(self):
        class Response:
            def raise_for_status(self):
                pass

            def json(self):
                return {'audios': [base64.b64encode(wav_bytes()).decode()]}

        for language, code, speaker, pace in (
            ('en', 'en-IN', 'ishita', 0.88), ('hi', 'hi-IN', 'priya', 0.97),
            ('kn', 'kn-IN', 'ishita', 0.97),
        ):
            with self.subTest(language=language), scratch_dir() as root, \
                 patch.object(settings, 'tts_engine', 'sarvam'), \
                 patch.object(settings, 'sarvam_api_key', 'test-key'), \
                 patch('httpx.post', return_value=Response()) as request:
                output = root / 'speech.wav'
                synthesize('342 out of 400.', output, language)
                self.assertEqual(output.read_bytes(), wav_bytes())
                payload = request.call_args.kwargs['json']
                self.assertEqual(payload['language_code'], code)
                self.assertEqual(payload['model'], 'bulbul:v3')
                self.assertEqual(payload['speaker'], speaker)
                self.assertEqual(payload['pace'], pace)
                self.assertEqual(payload['speech_sample_rate'], 16000)
                self.assertNotIn('test-key', str(payload))

    def test_missing_key_and_invalid_audio_fail_closed(self):
        with scratch_dir() as root, patch.object(settings, 'tts_engine', 'sarvam'), \
             patch.object(settings, 'sarvam_api_key', ''):
            with self.assertRaisesRegex(RuntimeError, 'API key is missing'):
                synthesize('Hello', root / 'speech.wav', 'en')

        class Response:
            def raise_for_status(self):
                pass

            def json(self):
                return {'audios': [base64.b64encode(b'not a wav').decode()]}

        with scratch_dir() as root, patch.object(settings, 'tts_engine', 'sarvam'), \
             patch.object(settings, 'sarvam_api_key', 'test-key'), \
             patch('httpx.post', return_value=Response()):
            with self.assertRaises((EOFError, wave.Error)):
                synthesize('Hello', root / 'speech.wav', 'en')


if __name__ == '__main__':
    unittest.main()
