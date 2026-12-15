"""Install the local IndicXlit transliteration model used for CSV names."""

from pathlib import Path

from huggingface_hub import snapshot_download

from app.config import ROOT


MODEL = ROOT / 'runtime/deployment/indicxlit/indicxlit_ct2_fp32'
FILES = ('model.bin', 'config.json', 'source_vocabulary.json', 'target_vocabulary.json')


def main():
    if all((MODEL / name).is_file() for name in FILES):
        print(f'IndicXlit name model ready: {MODEL}')
        return
    MODEL.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id='Singla0009/all-indic-transliteration',
        local_dir=str(MODEL),
        allow_patterns=list(FILES),
    )
    missing = [name for name in FILES if not (MODEL / name).is_file()]
    if missing:
        raise RuntimeError(f'IndicXlit download incomplete: {missing}')
    print(f'IndicXlit name model ready: {MODEL}')


if __name__ == '__main__':
    main()
