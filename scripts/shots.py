"""Print the aligned words shot by shot (cuts from project.json) so groups.txt can start a new block on every cut.
usage: python shots.py <project_dir>"""
import json, os, sys
P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
C = json.load(open(os.path.join(P, 'project.json'), encoding='utf-8'))
W = json.load(open(os.path.join(P, C.get('words', 'cut/words_fa.json')), encoding='utf-8'))
cuts = sorted({round(t, 3) for iv in C['broll_clips'] for t in iv} | set(C.get('aroll_cuts', [])))
isb = lambda t: any(a <= t < b for a, b in C['broll_clips'])
edges = [0.0] + [c for c in cuts if 0 < c < C['duration']] + [C['duration']]
for a, b in zip(edges, edges[1:]):
    ws = [f"{w['w']}@{w['s']:.2f}" for w in W if a <= w['s'] < b]
    print(f"--- {a:7.3f}-{b:7.3f} {'B-ROLL' if isb((a + b) / 2) else 'A-roll'}: " + ' '.join(ws))
