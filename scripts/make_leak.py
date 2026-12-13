"""Cut the light-leak transition clip from the editor's 4K pack (the one premiere-reel-builder uses).
usage: python make_leak.py <project_dir> [pack.mp4] [start_s] [len_s] [speed]
Default = the golden burn at 9.88 s, 0.80 s long, played at 165 % -> 12 frames at 23.976, brightest frames 3..8
(build.py default peak 8 puts the fully covering frame on the cut; Ad 1 used 6, a brightness dip, and the cut showed).
Do NOT use the pack's 4.96 s white->orange leak: its tail leaves a red haze on the next shot for 4 frames.
Prints each frame's mean brightness so "peak" can be set for another leak."""
import subprocess, sys, os, json, cv2
P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
PACK = sys.argv[2] if len(sys.argv) > 2 else 'D:/Video Editing/LL/FREE Light Leak Transitions Pack - 4K (ULTRA HD) [b-jt77qrRoA].mp4'
SS = float(sys.argv[3]) if len(sys.argv) > 3 else 9.88
LEN = float(sys.argv[4]) if len(sys.argv) > 4 else 0.80
SPD = float(sys.argv[5]) if len(sys.argv) > 5 else 1.65
C = json.load(open(os.path.join(P, 'project.json'), encoding='utf-8'))
out = os.path.join(P, 'hf', 'assets', C.get('leak', {}).get('src', 'leak_a.mp4'))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(SS), '-t', str(LEN), '-i', PACK, '-an', '-vf',
                f'setpts=PTS/{SPD},scale=-2:1920,crop=1080:1920,fps={C.get("fps", "24000/1001")},format=yuv420p',
                '-c:v', 'libx264', '-crf', '16', out], check=True)
v, cap = [], cv2.VideoCapture(out)
while True:
    ok, x = cap.read()
    if not ok: break
    v.append(int(cv2.resize(x, (27, 48)).mean()))
print(out, len(v), 'frames, brightness per frame:', v)
