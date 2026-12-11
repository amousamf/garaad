#!/usr/bin/env python3
"""Make Garaad's recorded English voice from audio/en/script.csv.

  python3 tools/voices/generate.py --max-priority 1     # make missing clips with ElevenLabs, then rebuild the list
  python3 tools/voices/generate.py --index-only         # only rebuild audio/en/lines.json from the mp3s already there

Needs ffmpeg. Generating needs ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID in the environment.
Clips you make by hand also work: name each mp3 by its id from script.csv, put it in audio/en/, and run --index-only.
To redo a clip, delete its mp3 (or change its text in script.csv) and run again.
"""
import argparse, csv, hashlib, json, os, subprocess, sys, tempfile, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUD = os.path.join(ROOT, 'audio', 'en')
SCRIPT = os.path.join(AUD, 'script.csv')
MADE = os.path.join(AUD, 'made.json')      # id -> text the clip was made from, so a changed line is made again

def rows():
    with open(SCRIPT, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def tts(text, out_path):
    key = os.environ['ELEVENLABS_API_KEY']; voice = os.environ['ELEVENLABS_VOICE_ID']
    body = {'text': text, 'model_id': os.environ.get('ELEVENLABS_MODEL') or 'eleven_v4',
            'voice_settings': {'stability': float(os.environ.get('ELEVENLABS_STABILITY') or 0.5),
                               'similarity_boost': float(os.environ.get('ELEVENLABS_SIMILARITY') or 0.85),
                               'speed': float(os.environ.get('ELEVENLABS_SPEED') or 0.9)}}
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128',
                                 data=json.dumps(body).encode(), method='POST',
                                 headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r, open(out_path, 'wb') as f:
                f.write(r.read()); return
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode('utf-8', 'replace')
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(5 * (attempt + 1)); continue
            raise SystemExit(f'ElevenLabs refused "{text}": HTTP {e.code} {msg}')

def clean(src, dst):
    """trim silence at both ends, even loudness, small mono mp3 for cheap tablets"""
    trim = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05'
    af = f'{trim},areverse,{trim},areverse,loudnorm=I=-16:TP=-1.5:LRA=11'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-ac', '1', '-ar', '22050',
                    '-b:a', '40k', dst], check=True)

def index(all_rows):
    lines, prefetch = {}, []
    for r in all_rows:
        p = os.path.join(AUD, r['id'] + '.mp3')
        if not os.path.exists(p): continue
        v = hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
        lines[r['text']] = f"{r['id']}.mp3?v={v}"
        if r['priority'] in ('1', '2'): prefetch.append(lines[r['text']])
    with open(os.path.join(AUD, 'lines.json'), 'w', encoding='utf-8') as f:
        json.dump({'lines': lines, 'prefetch': prefetch}, f, ensure_ascii=False, indent=0, sort_keys=True)
        f.write('\n')
    print(f'lines.json: {len(lines)} recorded lines, {len(prefetch)} saved for offline')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-priority', type=int, default=1)
    ap.add_argument('--limit', type=int, default=0, help='make at most this many clips (0 = no limit)')
    ap.add_argument('--index-only', action='store_true')
    a = ap.parse_args()
    all_rows = rows()
    made = json.load(open(MADE)) if os.path.exists(MADE) else {}
    if not a.index_only:
        todo = [r for r in all_rows if int(r['priority']) <= a.max_priority and
                (not os.path.exists(os.path.join(AUD, r['id'] + '.mp3')) or made.get(r['id']) not in (None, r['text']))]
        if a.limit: todo = todo[:a.limit]
        print(f'making {len(todo)} clips')
        with tempfile.TemporaryDirectory() as tmp:
            for n, r in enumerate(todo, 1):
                raw = os.path.join(tmp, 'raw.mp3')
                tts(r['text'], raw); clean(raw, os.path.join(AUD, r['id'] + '.mp3'))
                made[r['id']] = r['text']; print(f'{n}/{len(todo)} {r["id"]}')
        with open(MADE, 'w', encoding='utf-8') as f:
            json.dump(made, f, ensure_ascii=False, indent=0, sort_keys=True); f.write('\n')
    index(all_rows)

if __name__ == '__main__':
    main()
