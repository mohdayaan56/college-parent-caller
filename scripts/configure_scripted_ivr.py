"""Enable keypad-only announcements in an existing deployment; never dial."""
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def main():
    state = ROOT / 'runtime/deployment'
    values = {'COLLEGE_NAME': 'Vidyavardhaka College of Engineering, Mysuru',
              'SCRIPTED_IVR_ENABLED': 'true', 'LANGUAGE_MENU_KEYPAD_ONLY': 'true',
              'OLLAMA_ENABLED': 'false', 'LLM_GENERATE_REPLIES': 'false',
              'STREAMING_STT_ENABLED': 'false'}
    compose_path = state / 'compose.json'
    compose = json.loads(compose_path.read_text(encoding='utf-8'))
    for name in ('compose.json', 'caller-overrides.json'):
        target = state / name
        backup = state / (name + '.before-scripted-ivr')
        if target.exists() and not backup.exists():
            shutil.copy2(target, backup)
    compose['services']['caller']['environment'].update(values)
    override_path = state / 'caller-overrides.json'
    override = json.loads(override_path.read_text(encoding='utf-8')) if override_path.exists() else {}
    override.update(values)
    compose_path.write_text(json.dumps(compose, indent=2), encoding='utf-8')
    override_path.write_text(json.dumps(override, indent=2), encoding='utf-8')
    print('Enabled keypad-only college announcements. Recreate only caller to apply. No call placed.')


if __name__ == '__main__':
    main()
