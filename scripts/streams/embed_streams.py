"""(v153) Put streams.json (build_streams.py's output) into STREAM_DATA in docs/index.html: each stream's particles (b64), count, release
window, smoothing width and the build's comparison with its observed track; the observed track (trk, med, trkRef) is kept, then refreshed
by embed_tracks.py (run it next, with the page served on localhost:8765). Run from this folder."""
import json, re
S = {o['name']: o for o in json.load(open('streams.json'))}
path = '../../docs/index.html'; s = open(path).read()
m = re.search(r'const STREAM_DATA = (\[.*?\]);\n', s, re.S); D = json.loads(m.group(1))
for o in D:
    n = S[o['name']]
    for k in ['tStart', 'tEnd', 'n', 'w', 'b64', 'L', 'pop', 'col', 'label', 'prog']: o[k] = n[k]
s = s[:m.start(1)] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
open(path, 'w').write(s); print('embedded', len(D), 'streams;', sum(len(o['b64']) for o in D), 'bytes of particles')
