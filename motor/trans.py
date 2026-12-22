"""Applies dossier-style transitions between the scene clips (clips/NN.mp4) and burns in the subtitles.
Timing is preserved: each transition is centred on the scene boundary, using the
neighbouring scene's edge frame (frozen) for the short overlap. Run inside the work dir (motor.py copies it there).
usage: python3 trans.py --edges [indices]   -> trans/NN.mp4
Kinds: zoom, dissolve, cut, paper, flash. Any other name (old videos) is drawn as zoom."""
import json, subprocess, numpy as np, cv2, sys, os
from multiprocessing import Pool
FPS=30; W,H=1920,1080; IN='clips'; OUT='trans'
S=json.load(open('scenes.json')); P=json.load(open('plan.json'))
cum=np.array([p['start'] for p in P]+[P[-1]['start']+P[-1]['dur']]); fr=np.round(cum*FPS).astype(int)
os.makedirs(OUT,exist_ok=True); os.makedirs('edges',exist_ok=True)
HALF={'zoom':.2,'paper':.3,'flash':.2,'dissolve':.5,'cut':0}
def _hex(h,d):
    h=(h or d).lstrip('#'); h=h if len(h)==6 else d.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)
C=json.load(open('cores.json')) if os.path.exists('cores.json') else {}
BG=_hex(C.get('fundo'),'#0B0B0B'); FG=_hex(C.get('texto'),'#F2F2F2'); AC=_hex(C.get('destaque') or C.get('texto'),'#F2F2F2')
BGT=tuple(float(x) for x in BG)
TR=json.load(open('transitions.json')) if os.path.exists('transitions.json') else None
def kind(i): k=TR[i]['kind'] if TR else 'zoom'; return k if k in HALF else 'zoom'   # the spy and computer effects were removed (Filipe, 22/12/2026)
def half(i):
    t=TR[i] if TR and TR[i]['kind'] in HALF else {}
    h=int(round(float(t.get('dur',2*HALF[kind(i)]))/2*FPS))
    return min(h,(fr[i+1]-fr[i])//2,(fr[i+2]-fr[i+1])//2)
ease=lambda p:p*p*(3-2*p)
def zoom(img,z,cx=W/2,cy=H/2):
    M=np.array([[z,0,cx*(1-z)],[0,z,cy*(1-z)]],np.float32)
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def T(k,A,B,p):
    e=ease(p)
    if k=='cut': return A if p<.5 else B
    if k=='zoom':  # push in and dip: A pushes in and darkens, B settles from a slight zoom; no text ghosting
        if p<.5: q=ease(p*2); w=(1-q)**1.3; return zoom(A,1+0.06*q)*w+BG*(1-w)
        q=ease((p-.5)*2); w=q**0.8; return zoom(B,1.05-0.05*q)*w+BG*(1-w)
    if k=='dissolve':
        return zoom(A,1+0.02*e)*(1-e)+B*e
    if k=='paper':
        x=W*(1-e); ang=-2.5*(1-e)
        M=cv2.getRotationMatrix2D((W/2,H/2),ang,1.0); M[0,2]+=x
        Bw=cv2.warpAffine(B,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=BGT)
        m=cv2.warpAffine(np.ones((H,W),np.float32),M,(W,H),flags=cv2.INTER_LINEAR,borderValue=0)
        sh=cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,-40],[0,1,20]]),(W,H)),(0,0),25)*0.7
        bgA=zoom(A,1-0.03*e)*(1-0.45*e)+BG*(0.45*e)
        bgA=bgA*(1-sh[:,:,None])
        return bgA*(1-m[:,:,None])+Bw*m[:,:,None]
    if k=='flash':
        w=(1-abs(2*p-1))**1.6*0.92; base=A if p<.5 else B
        return base+(np.maximum(FG,AC)-base)*w
    raise ValueError(k)
def edges(i):
    if all(os.path.exists(e) and os.path.getmtime(e)>=os.path.getmtime(f'{IN}/{i:02d}.mp4')-120 for e in (f'edges/{i:02d}_first.png',f'edges/{i:02d}_last.png')): return i   # clips.py already wrote them
    cap=cv2.VideoCapture(f'{IN}/{i:02d}.mp4'); ok,first=cap.read(); last=first
    while True:
        ok,f=cap.read()
        if not ok: break
        last=f
    cv2.imwrite(f'edges/{i:02d}_first.png',first); cv2.imwrite(f'edges/{i:02d}_last.png',last); return i
def sub_(p):
    o=cv2.imread(p,cv2.IMREAD_UNCHANGED); return np.ascontiguousarray(o[:,:,:3]),np.ascontiguousarray(o[:,:,3].astype(np.float32)/255)
def job(i):
    p=P[i]; N=fr[i+1]-fr[i]
    hp=half(i-1) if i>0 else 0; hn=half(i) if i<len(S)-1 else 0
    Al=cv2.imread(f'edges/{i-1:02d}_last.png').astype(np.float32) if i>0 else None
    Bf=cv2.imread(f'edges/{i+1:02d}_first.png').astype(np.float32) if i<len(S)-1 else None
    subs=[] if os.environ.get('POPDOCS_LEGENDAS')=='0' else [(a,b,sub_(f'subs/{i:02d}_{m}.png')) for m,(a,b,_) in enumerate(p['subs'])]
    cap=cv2.VideoCapture(f'{IN}/{i:02d}.mp4')
    pr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        *(['-c:v','h264_nvenc','-preset','p7','-tune','hq','-rc','vbr','-cq','17','-b:v','0','-spatial-aq','1','-temporal-aq','1','-bf','3','-profile:v','high'] if os.environ.get('POPDOCS_NVENC')=='1' else ['-c:v','libx264','-preset','slow','-crf','15']),'-pix_fmt','yuv420p',f'{OUT}/{i:02d}.mp4'],stdin=subprocess.PIPE)   # compressão final do vídeo (o mix só copia): mais qualidade para o YouTube recomprimir
    last=None
    for l in range(N):
        ok,f=cap.read()
        if not ok: f=last
        last=f; out=f   # most frames have no transition: they stay in 8 bits, which is much faster
        if l<hp: out=np.clip(T(kind(i-1),Al,f.astype(np.float32),(hp+l+0.5)/(2*hp)),0,255).astype(np.uint8)
        elif l>=N-hn: out=np.clip(T(kind(i),f.astype(np.float32),Bf,(l-(N-hn)+0.5)/(2*hn)),0,255).astype(np.uint8)
        t=l/FPS
        for a_,b_,(sr,sa) in subs:
            if a_-0.1<=t<=b_+0.1:
                w=np.float32(min(1,(t-(a_-0.1))/0.12,((b_+0.1)-t)/0.12)); out[780:]=cv2.blendLinear(out[780:],sr,1-sa*w,sa*w)
        if i==0: out=cv2.convertScaleAbs(out,alpha=min(1,(l+1)/(0.5*FPS)))
        if i==len(S)-1: out=cv2.convertScaleAbs(out,alpha=min(1,(N-l)/(1.5*FPS)))
        pr.stdin.write(np.ascontiguousarray(out).data)
    pr.stdin.close(); pr.wait(); return i
if __name__=='__main__':
    only=[int(x) for x in sys.argv[1:] if x!='--edges']
    cv2.setNumThreads(1)
    with Pool(min(6,os.cpu_count() or 4),initializer=cv2.setNumThreads,initargs=(1,)) as pl:
        need=sorted({j for i in (only or range(len(S))) for j in (i-1,i,i+1) if 0<=j<len(S)}) if '--edges' in sys.argv else []
        list(pl.imap_unordered(edges,need))
        for i in pl.imap_unordered(job,sorted(only or range(len(S)),key=lambda i:fr[i]-fr[i+1])): print(i,end=' ',flush=True)
    open(f'{OUT}/list.txt','w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(S))))
    print()
