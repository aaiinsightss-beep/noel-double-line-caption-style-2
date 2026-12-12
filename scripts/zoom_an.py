"""Estimate per-frame scale/translation of a video relative to the first frame of each shot (ORB + partial affine)."""
import cv2, sys, numpy as np
f=sys.argv[1]; cap=cv2.VideoCapture(f); fps=cap.get(5); step=int(sys.argv[2]) if len(sys.argv)>2 else 3
orb=cv2.ORB_create(1500); prev=None; ref=None; i=0; S=1.0; out=[]
while True:
    ok,im=cap.read()
    if not ok: break
    if i%step==0:
        g=cv2.cvtColor(cv2.resize(im,(360,640)),cv2.COLOR_BGR2GRAY)
        k,d=orb.detectAndCompute(g,None)
        if prev is not None and d is not None and prev[1] is not None:
            m=cv2.BFMatcher(cv2.NORM_HAMMING,True).match(prev[1],d)
            if len(m)>30:
                a=np.float32([prev[0][x.queryIdx].pt for x in m]);b=np.float32([k[x.trainIdx].pt for x in m])
                M,inl=cv2.estimateAffinePartial2D(a,b,ransacReprojThreshold=2)
                if M is not None and inl.sum()>25:
                    s=np.hypot(M[0,0],M[1,0]); S*=s; out.append((i/fps,s,S,'ok'))
                else: S=1.0; out.append((i/fps,1,1,'CUT'))
            else: S=1.0; out.append((i/fps,1,1,'CUT'))
        prev=(k,d)
    i+=1
for t,s,SS,flag in out: print('%.2f %.4f %.4f %s'%(t,s,SS,flag))
