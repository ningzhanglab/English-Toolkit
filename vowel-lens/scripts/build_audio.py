"""Prepare optional offline word audio. Dry run uses only Python's standard library."""
import argparse
import json
from pathlib import Path
import re
import shutil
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

def targets():
    practice = HTML.split('const P={')[1].split('let pg=')[0]
    words = set(re.findall(r"(?:'|;)([a-z]+)(?: \([nv]\.\))?\|", practice))
    pairs = re.findall(r"\['([a-z]+)','([a-z]+)'\]", HTML.split('const V={')[1].split('const CA=')[0])
    words.update(w for pair in pairs for w in pair)
    return words

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download', action='store_true', help='mirror attributed Commons files')
    parser.add_argument('--generate', action='store_true', help='make local WAV candidates with Kokoro')
    parser.add_argument('--all', action='store_true', help='include non-exercise dictionary words')
    parser.add_argument('--publish-reviewed', action='store_true', help='copy only approved candidates from reviewed.txt')
    args = parser.parse_args()
    words = targets()
    staged = ROOT / '.audio-review'
    audio = ROOT / 'audio'
    supplements = json.loads((ROOT / 'teaching.json').read_text(encoding='utf8'))
    for word, entry in supplements.items():
        WORDS[word] = entry
    if args.all:
        words.update(WORDS)
    plan = {}
    for w in sorted(words):
        for i, pr in enumerate(WORDS[w][2]):
            key = w if i == 0 else w + '~' + str(i)
            if key not in SOURCES and w != 'read':
                plan[key] = encode(pr)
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
            shutil.copyfile(staged / (key + '.wav'), audio / (key + '.wav'))
    files = sorted(p.name for p in audio.iterdir() if p.suffix in ('.ogg','.wav'))
    (audio / 'files.json').write_text(json.dumps(files), encoding='utf8')

if __name__ == '__main__':
    main()
