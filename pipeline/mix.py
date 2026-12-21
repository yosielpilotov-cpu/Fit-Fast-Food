import json, sys, numpy as np, soundfile as sf, wave
lang=sys.argv[1]; tl=json.load(open(f"tl_{lang}.json")); SR=44100; T=tl["total"]; N=int(T*SR); t=np.arange(N)/SR
rng=np.random.default_rng(3)
def hz(m): return 440*2**((m-69)/12)
def add(buf,at,sig,g=1.0):
    i=int(at*SR); j=min(N,i+len(sig))
    if 0<=i<N: buf[i:j]+=g*sig[:j-i]
def lp(x,k): return np.convolve(x,np.ones(k)/k,mode='same')
mus=np.zeros(N); BPM=104; beat=60/BPM
def marimba(m,d=0.6):
    n=int(d*SR); tt=np.arange(n)/SR; f=hz(m)
    return (np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*f*4*tt)*np.exp(-tt*30))*np.exp(-tt*7)
def kick():
    n=int(0.3*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*(50+90*np.exp(-tt*25))*tt)*np.exp(-tt*9)
def clap():
    n=int(0.15*SR); tt=np.arange(n)/SR; return lp(rng.standard_normal(n),3)*np.exp(-tt*28)
def shaker():
    n=int(0.06*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n); x=x-lp(x,6); return x*np.exp(-tt*60)
def bass(m,d):
    n=int(d*SR); tt=np.arange(n)/SR; f=hz(m); s=np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt)
    e=np.minimum(1,tt/0.01)*np.exp(-tt*2.5); return s*e
def pad(notes,d):
    n=int(d*SR); tt=np.arange(n)/SR; s=sum(np.sin(2*np.pi*hz(m)*tt)+0.2*np.sin(2*np.pi*hz(m)*2*tt) for m in notes)/len(notes)
    e=np.minimum(1,tt/0.4)*np.minimum(1,(d-tt)/0.4); return s*e
prog=[(60,[60,64,67,72]),(57,[57,60,64,69]),(53,[53,57,60,65]),(55,[55,59,62,67])]  # C Am F G
bar=4*beat; nb=int(T/bar)+1
for b in range(nb):
    x0=b*bar; root,ch=prog[b%4]
    add(mus,x0,pad([n+12 for n in ch[:3]],bar),0.08)
    add(mus,x0,bass(root-24,beat*1.5),0.35); add(mus,x0+beat*2,bass(root-24,beat*1.5),0.3); add(mus,x0+beat*3.5,bass(root-24+7,beat*0.5),0.2)
    for k in range(8):  # marimba arpeggio
        add(mus,x0+k*beat/2,marimba(ch[[0,2,1,3,2,1,3,2][k]]+12),0.16)
    for k in range(4):
        add(mus,x0+k*beat,kick(),0.45 if k in (0,2) else 0.0)
        if k in (1,3): add(mus,x0+k*beat,clap(),0.22)
    for k in range(8): add(mus,x0+k*beat/2+beat/4,shaker(),0.08)
e=int((T-1.5)*SR); mus[e:]*=np.linspace(1,0,N-e); mus[:int(0.3*SR)]*=np.linspace(0,1,int(0.3*SR))
mus/=np.max(np.abs(mus))
import os
if os.path.exists("music_track.wav"):   # use a real music track instead of the synth
    mt,_=sf.read("music_track.wav"); mt=mt.mean(1) if mt.ndim>1 else mt
    if len(mt)<N: mt=np.tile(mt,N//len(mt)+1)
    mt=mt[:N].copy(); f=int(1.5*SR); mt[-f:]*=np.linspace(1,0,f); mt[:int(0.2*SR)]*=np.linspace(0,1,int(0.2*SR))
    mus=mt/np.max(np.abs(mt))
# sfx
sfx=np.zeros(N); off=tl["offsets"]
def pop():
    n=int(0.12*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*(900-500*tt/0.12)*tt)*np.exp(-tt*35)
def ding():
    n=int(0.6*SR); tt=np.arange(n)/SR; return (np.sin(2*np.pi*1568*tt)+0.5*np.sin(2*np.pi*2093*tt))*np.exp(-tt*7)
def whoosh():
    n=int(0.35*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n); return lp(x,4)*np.sin(np.pi*tt/0.35)**2
def buzzer():
    n=int(0.35*SR); tt=np.arange(n)/SR; return np.sign(np.sin(2*np.pi*110*tt))*0.5*np.exp(-tt*4)
for i,o in enumerate(off):
    if i: add(sfx,o-0.05,whoosh(),0.10)
    add(sfx,o+0.05,pop(),0.25)
CUES=sys.argv[2] if len(sys.argv)>2 else "dyk1"
if CUES=="ld4":   # --- Label Decoder #4 (coffee creamer) cues, match decoder.py ---
    add(sfx,off[0]+2.1,buzzer(),0.14)
    add(sfx,off[1]+1.2,buzzer(),0.2)
    for st in (3.05,3.68,4.4): add(sfx,off[1]+st,pop(),0.2)
    add(sfx,off[2]+1.45,whoosh(),0.08); add(sfx,off[2]+3.55,ding(),0.15); add(sfx,off[2]+6.4,pop(),0.22)
    add(sfx,off[3]+0.7,whoosh(),0.08); add(sfx,off[3]+2.65,ding(),0.15); add(sfx,off[3]+4.2,pop(),0.18); add(sfx,off[3]+4.9,ding(),0.12)
    add(sfx,off[4]+1.5,buzzer(),0.22)
    add(sfx,off[5]+0.5,ding(),0.2); add(sfx,off[5]+1.2,pop(),0.2)
elif CUES=="ld3":   # --- Label Decoder #3 (protein bar) cues, match decoder.py ---
    add(sfx,off[0]+0.3,pop(),0.2); add(sfx,off[0]+1.2,pop(),0.2); add(sfx,off[0]+3.4,buzzer(),0.16)
    add(sfx,off[1]+1.5,whoosh(),0.08); add(sfx,off[1]+2.8,ding(),0.15)
    add(sfx,off[1]+3.9,pop(),0.15); add(sfx,off[1]+5.1,pop(),0.15)
    add(sfx,off[2]+0.6,pop(),0.15)
    for st in (2.5,3.15): add(sfx,off[2]+st,pop(),0.2)
    add(sfx,off[2]+4.25,buzzer(),0.18)
    add(sfx,off[3]+0.6,whoosh(),0.08); add(sfx,off[3]+2.1,ding(),0.15); add(sfx,off[3]+2.2,pop(),0.15)
    for k in range(5): add(sfx,off[3]+3.3+k*0.15,pop(),0.08)
    add(sfx,off[4]+1.5,buzzer(),0.22)
    add(sfx,off[5]+0.5,ding(),0.2); add(sfx,off[5]+1.2,pop(),0.2)
elif CUES=="ld2":   # --- Label Decoder #2 cues (scene-local seconds match decoder.py) ---
    add(sfx,off[0]+0.2,pop(),0.2); add(sfx,off[0]+2.1,pop(),0.2); add(sfx,off[0]+3.5,buzzer(),0.16)
    add(sfx,off[1]+1.4,whoosh(),0.08); add(sfx,off[1]+3.6,ding(),0.15)
    add(sfx,off[1]+3.4,pop(),0.15); add(sfx,off[1]+3.8,pop(),0.15); add(sfx,off[1]+6.3,buzzer(),0.18)
    add(sfx,off[2]+0.3,whoosh(),0.08); add(sfx,off[2]+1.9,ding(),0.15)
    for k in range(5): add(sfx,off[2]+3.4+k*0.18,pop(),0.08)
    add(sfx,off[3]+1.6,pop(),0.2); add(sfx,off[3]+3.0,whoosh(),0.1); add(sfx,off[3]+5.0,pop(),0.18)
    add(sfx,off[4]+1.9,buzzer(),0.22)
    for k in range(3): add(sfx,off[5]+4.4+k*1.0,ding(),0.16)
    add(sfx,off[6]+0.5,ding(),0.2); add(sfx,off[6]+1.2,pop(),0.2)
else:             # --- Did You Know #1 (fiber) cues, match didyouknow.py ---
    for k in range(10): add(sfx,off[0]+1.2+k*0.08,pop(),0.07)
    add(sfx,off[0]+2.4,buzzer(),0.14); add(sfx,off[0]+3.9,ding(),0.15)
    add(sfx,off[1]+1.2,pop(),0.2); add(sfx,off[1]+3.4,ding(),0.12)
    for st in (0.8,2.2,3.3): add(sfx,off[2]+st,pop(),0.2)
    add(sfx,off[3]+1.3,whoosh(),0.1); add(sfx,off[3]+2.5,ding(),0.18)
    for st in (1.2,1.9,2.5,3.2): add(sfx,off[4]+st,pop(),0.18)
    for st in (2.3,3.1,3.7): add(sfx,off[5]+st,ding(),0.14)
    add(sfx,off[6]+0.5,ding(),0.2); add(sfx,off[6]+1.2,pop(),0.2)
voice,_=sf.read(f"voice_{lang}.wav"); voice=np.pad(voice,(0,max(0,N-len(voice))))[:N]; voice=voice/np.max(np.abs(voice))*0.9
ve=lp(np.abs(voice),int(0.2*SR)); duck=1-0.55*np.clip(ve/0.04,0,1)
mix=(mus*0.5+sfx)*duck*0.55+voice; mix=mix/np.max(np.abs(mix))*0.95
with wave.open(f"audio_{lang}.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print(lang,"ok",T)
