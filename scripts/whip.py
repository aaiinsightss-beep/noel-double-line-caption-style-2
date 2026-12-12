"""Pre-build the whip-pan frames for every cut in project.json "whips" (reference Ad 2 4.21-4.46 s, outdoor -> kitchen):
the old shot pans half a frame left in 4 f (power2.in), the new shot slides in from the right in 5 f (power2.out),
mirrored copies fill the gap (the reference shows two copies of the speaker for a frame), horizontal motion blur follows
the speed.  Writes hf/assets/whip_<i>.mp4 = 9 frames starting at cut-4; build.py lays it over the camera layer.
usage: python whip.py <project_dir>
Why a pre-built clip: in HyperFrames, two <video> elements on the same footage at the same time drop a frame (black half
frame on the cut), and CSS -webkit-box-reflect does not render on its video frames."""
import cv2, numpy as np, subprocess, os, sys, json, tempfile
P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
C = json.load(open(os.path.join(P, 'project.json'), encoding='utf-8'))
num, den = (C.get('fps', '24000/1001') + '/1').split('/')[:2]
FPS = float(num) / float(den)
SHIFT, BLUR = 560, 90                        # px travel (about half the frame) and peak horizontal blur sigma
c = cv2.VideoCapture(os.path.join(P, C['video']))
def shot(f):
    c.set(1, f); ok, x = c.read(); assert ok, f; return x
for wi, T in enumerate(C.get('whips', [])):
    T = int(round(T * FPS))                  # first frame of the new shot
    plan = [(T - 4 + k, -SHIFT * (k / 4) ** 2, BLUR * (k / 4) ** 2) for k in range(4)]            # out-going
    plan += [(T + k, SHIFT * (1 - (1 - (1 - k / 5) ** 2)), BLUR * (1 - k / 5) ** 2) for k in range(5)]  # in-coming
    tmp = tempfile.mkdtemp()
    for i, (f, x, sig) in enumerate(plan):
        im = shot(f); m = im[:, ::-1]
        canvas = np.hstack([m, im, m])
        x0 = int(round(im.shape[1] - x)); fr = canvas[:, x0:x0 + im.shape[1]]
        if sig > 0.5: fr = cv2.GaussianBlur(fr, (0, 0), sigmaX=sig, sigmaY=0.01)
        cv2.imwrite(os.path.join(tmp, f'{i:02d}.png'), fr)
    out = os.path.join(P, 'hf', 'assets', f'whip_{wi}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', C.get('fps', '24000/1001'), '-i', os.path.join(tmp, '%02d.png'),
                    '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', out], check=True)
    print('whip', wi, 'cut frame', T, '->', out)
