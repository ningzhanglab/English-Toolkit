"""Prepare optional offline word audio. Dry run uses only Python's standard library."""
import argparse
import array
import hashlib
import sys
import wave
import json
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / 'index.html').read_text(encoding='utf8')
SOURCES = dict(re.findall(r"^ \['([^']+)','([a-f0-9]/[a-f0-9]{2}/[^']+\.ogg)',", HTML, re.M))
WORDS = json.loads((ROOT / 'words.json').read_text(encoding='utf8'))
# Kokoro's American English input alphabet (not dictionary IPA).
PHONES = dict(zip("AA AE AH AO AW AY B CH D DH EH ER EY F G HH IH IY JH K L M N NG OW OY P R S SH T TH UH UW V W Y Z ZH".split(),
                  "ɑ æ ʌ ɔ W I b ʧ d ð ɛ ɜ A f ɡ h ɪ i ʤ k l m n ŋ O Y p ɹ s ʃ t θ ʊ u v w j z ʒ".split()))

def encode(pr):
    output = ''
    for token in pr.split():
        base = token.rstrip('012')
        if token in ('AH0', 'ER0'):
            output += 'ə' if token == 'AH0' else 'əɹ'
        else:
            output += {'1':'ˈ', '2':'ˌ'}.get(token[-1], '') + PHONES[base]
            if base == 'ER':
                output += 'ɹ'
    return output

def pair_words(mixed_only=False):
    charts = HTML.split('const V={')[1].split('const CA=')[0]
    pairs = re.findall(r"\['([a-z]+)','([a-z]+)'\]", charts)
    people = dict(re.findall(r"^ \['([^']+)','[^']+\.ogg','([^']+)'", HTML, re.M))
    return {w for a,b in pairs if not mixed_only or not people.get(a) or people.get(a)!=people.get(b) for w in (a,b)}


def contexts():
    choices = HTML.split('const contexts=new Map([')[1].split(']);')[0]
    return set(re.findall(r"^ \['(\w+)',\['", choices, re.M))


def targets():
    practice = HTML.split('const P={')[1].split('let pg=')[0]
    words = set(re.findall(r"(?:'|;)([a-z]+)(?: \([nv]\.\))?\|", practice))
    return words | pair_words()


def plan_for(words, all_variants=False):
    pairs = pair_words(True)
    senses = contexts()
    plan = {}
    for w in sorted(words):
        if w == 'read':
            continue  # Both senses already have their own recordings.
        for i, pr in enumerate(WORDS[w][2]):
            if i and w not in senses and not all_variants:
                continue
            key = w if i == 0 else w + '~' + str(i)
            if key not in SOURCES or w in pairs:
                phones = encode(pr)
                # Short tokens can acquire a spurious vowel. Keep the auditioned phrasing.
                if key in ('red','bed'):
                    phones += '.'
                if key in 'ship sip sun short soup sin sing saw so very wary live'.split():
                    phones = ' ' + phones + ' ,'
                plan[key] = phones
    return plan


def write_pcm(dest, raw):
    pcm = array.array('h', raw)
    if sys.byteorder != 'little':
        pcm.byteswap()
    peak = max(map(abs, pcm), default=0)
    if peak < 900 or not 4320 < len(pcm) < 96000:
        raise ValueError(f'Check audio length or level: {dest.name}')
    scale = min(4, 26500 / peak)
    out = array.array('h', (round(x * scale) for x in pcm))
    if sys.byteorder != 'little':
        out.byteswap()
    with wave.open(str(dest), 'wb') as stream:
        stream.setparams((1, 2, 24000, 0, 'NONE', 'NONE'))
        stream.writeframes(out.tobytes())


# End points in milliseconds apply only to the reviewed takes of cup, ship and sip.
RELEASES = {
    "5abc491d84de5076d35956f7b7bddffbe7b62b9d2262004a80c8071a5b31d023": 697,
    "7b674d768dad0e260c704fca25a6477ac4a526d08623ac398bc236f3d97299d5": 691,
    "d6ee74234353cfcf0417e053f96e70e96ee8e3f44573002416c1cb304375b0ce": 694,
}


def publish(src, dest):
    with wave.open(str(src), 'rb') as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, 24000):
            raise ValueError(src)
        samples = array.array('h', f.readframes(f.getnframes()))
    if sys.byteorder != 'little':
        samples.byteswap()
    end = RELEASES.get(hashlib.sha256(src.read_bytes()).hexdigest())
    if end:
        samples = samples[:end*24]
        for n in range(360):
            samples[-n-1] = round(samples[-n-1]*n/360)
    active = [i for i in range(0, len(samples), 240) if max(map(abs, samples[i:i+240])) > 300]
    if not active:
        raise ValueError(src)
    samples = samples[max(0, active[0]-2400):active[-1]+2880]
    if end:
        samples.extend([0]*2400)
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(str(dest), 'wb') as f:
        f.setparams((1, 2, 24000, 0, 'NONE', 'NONE'))
        f.writeframes(samples.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download', action='store_true', help='mirror attributed Commons files')
    parser.add_argument('--generate', action='store_true', help='make local WAV candidates with Kokoro')
    parser.add_argument('--all', action='store_true', help='include non-exercise dictionary words')
    parser.add_argument('--publish-reviewed', action='store_true', help='copy only approved candidates from reviewed.txt')
    parser.add_argument('--plan', type=Path, help='export Kokoro input by pronunciation key')
    args = parser.parse_args()
    words = targets() | contexts() | set(re.findall(r"ex:\['(\w+)'", HTML))
    staged = ROOT / '.audio-review'
    audio = ROOT / 'audio'
    supplements = json.loads((ROOT / 'teaching.json').read_text(encoding='utf8'))
    for word, entry in supplements.items():
        WORDS[word] = entry
    if args.all:
        words.update(WORDS)
    plan = plan_for(words, args.all)
    if args.plan:
        args.plan.write_text(json.dumps(plan, sort_keys=True), encoding='utf8')
    print(len(words), 'distinct words,', len(SOURCES), 'Commons entries,', len(plan), 'candidate pronunciations')
    if not (args.download or args.generate or args.publish_reviewed):
        return
    staged.mkdir(exist_ok=True)
    audio.mkdir(exist_ok=True)
    if args.download:
        for path in SOURCES.values():
            dest = audio / Path(path).name
            if dest.exists():
                continue
            req = urllib.request.Request('https://upload.wikimedia.org/wikipedia/commons/' + path,
                headers={'User-Agent':'English-Toolkit/1.0 (https://github.com/ningzhanglab/English-Toolkit)'})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = resp.read()
            if not data.startswith(b'OggS'):
                raise ValueError(path)
            dest.write_bytes(data)
    if args.generate:
        from kokoro import KPipeline
        import soundfile
        pipe = KPipeline(lang_code='a')
        for key, phones in plan.items():
            dest = staged / (key + '.wav')
            if dest.exists():
                continue
            result = next(pipe.generate_from_tokens(phones, voice='af_heart'))
            soundfile.write(dest, result.audio.numpy(), 24000)
    if args.publish_reviewed:
        for key in (staged / 'reviewed.txt').read_text().splitlines():
            if key not in plan:
                raise ValueError(key)
            publish(staged / (key + '.wav'), audio / (key + '.wav'))
    if args.download or args.publish_reviewed:
        from audio_levels import build
        build()


if __name__ == '__main__':
    main()
