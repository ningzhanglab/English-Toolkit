"""Build lightweight 10 ms amplitude tracks for the static player."""
import array
import json
import math
import sys
import wave
from pathlib import Path

AUDIO = Path(__file__).resolve().parents[1] / 'audio'


def normalized(env):
    if not env or max(env) < 1:
        raise ValueError('Empty or silent clip')
    peak = max(env)
    # Smooth short spikes, and preserve quiet consonants.
    return [round(100 * math.sqrt(sum(env[max(i-2, 0):i+3]) /
                  (len(env[max(i-2, 0):i+3]) * peak))) for i in range(len(env))]


def pcm_levels(samples, width):
    return [math.sqrt(sum(x*x for x in samples[i:i+width])/width)
            for i in range(0, len(samples), width)]


def track(path):
    if path.suffix == '.wav':
        with wave.open(str(path), 'rb') as stream:
            assert stream.getsampwidth() == 2 and stream.getnchannels() == 1
            width = stream.getframerate() // 100
            pcm = array.array('h', stream.readframes(stream.getnframes()))
            if sys.byteorder != 'little':
                pcm.byteswap()
    else:
        import soundfile as sf
        samples, rate = sf.read(path, always_2d=True)
        width = rate // 100
        pcm = (samples.mean(axis=1) * 32767).astype('int32').tolist()
    return normalized(pcm_levels(pcm, width))


def build(existing=None):
    entries = {}
    for path in sorted(AUDIO.iterdir()):
        if path.suffix not in ('.ogg', '.wav'):
            continue
        if existing and path.name in existing:
            entries[path.name] = existing[path.name]
        else:
            entries[path.name] = track(path)
    (AUDIO / 'levels.json').write_text(json.dumps(entries, separators=(',', ':'))+'\n')
    (AUDIO / 'files.json').write_text(json.dumps(list(entries), indent=1)+'\n')


if __name__ == '__main__':
    build()
