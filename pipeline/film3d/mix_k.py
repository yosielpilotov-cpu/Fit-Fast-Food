# voice_k.wav + approved music (110 BPM, starts on a beat) + material sounds on the exact hit -> audio_k.wav
import numpy as np, soundfile as sf, json
SR=44100; B=60/110; T=50*B; N=int(T*SR); t=np.arange(N)/SR; rng=np.random.default_rng(3)
def add(buf,at,s,g):
    i=max(0,int(at*SR)); j=min(N,i+len(s)); buf[i:j]+=g*s[:j-i]
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=np.exp(-((np.log(np.maximum(f,1))-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**4); y=np.fft.irfft(X,len(x)); return y/np.max(np.abs(y))
nz=lambda n: rng.standard_normal(n)
def tt(d): return np.arange(int(d*SR))/SR
def thud(d=.3,f=90,c=.5): u=tt(d); return np.sin(2*np.pi*(f*u+60/40*(1-np.exp(-u*40))))*np.exp(-u*15)+c*bp(nz(len(u)),250,2500)*np.exp(-u*60)
def clink(f): u=tt(.5); return sum(a*np.sin(2*np.pi*f*k*u)*np.exp(-u*q) for a,k,q in ((.6,1,14),(.35,2.32,22),(.2,3.9,34)))+.5*bp(nz(len(u)),2000,7000)*np.exp(-u*120)
def whip(d=.26,lo=500,hi=5000): u=tt(d); return bp(nz(len(u)),lo,hi)*np.sin(np.pi*np.minimum(1,u/d)**1.8)**2
def tick(): u=tt(.07); return bp(nz(len(u)),1500,8000)*np.exp(-u*90)
def splash(d=.6): u=tt(d); return bp(nz(len(u)),700,6000)*np.exp(-u*8)*np.minimum(1,u/.008)
def pour(d):
    u=tt(d); y=.7*bp(nz(len(u)),350,2600)
    for _ in range(int(d*18)):
        k=tt(.06); j=int(rng.uniform(0,d-.08)*SR); f=rng.uniform(420,980); y[j:j+len(k)]+=rng.uniform(.25,.7)*np.sin(2*np.pi*(f+3500*k)*k)*np.exp(-k*70)
    return y*np.minimum(1,u/.04)*np.minimum(1,(d-u)/.15)
def grains(d,n): 
    y=np.zeros(int((d+.1)*SR))
    for _ in range(n): j=int(rng.beta(2,2)*d*SR); k=tick(); y[j:j+len(k)]+=rng.uniform(.2,.9)*k
    return y
def chime(f=1568): u=tt(.7); return (np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*1.335*u))*np.exp(-u*7)
def riser(d): u=tt(d); return bp(nz(len(u)),600,6500)*(u/d)**3
b=lambda k:k*B; S=np.zeros(N)
add(S,0,pour(b(3)),.20); add(S,0,thud(),.35)
add(S,b(3),thud(.45,70),.8); add(S,b(3)-.12,whip(),.16)
add(S,b(5)-.05,whip(.5,300,3500),.22); add(S,b(5),thud(),.45)
add(S,b(6.5),thud(.2,140),.4); add(S,b(6.5),pour(b(2.5)),.24)
add(S,b(9),thud(.4,75),.75); add(S,b(9),splash(),.22); add(S,b(9)+.05,clink(2100),.14)
add(S,b(10.5),thud(.3,110),.6); add(S,b(10.5),grains(.6,34),.30)
add(S,b(12)-.06,whip(),.24); add(S,b(12),thud(.2,130),.4); add(S,b(12.5),thud(.4,70),.75); add(S,b(12.5),clink(1650),.16)
add(S,b(15),thud(.35,80,1),1.0); add(S,b(15),tick(),.6); add(S,b(15),whip(.4,300,3000),.12); add(S,b(16.5),whip(.3),.16); add(S,b(17),chime(1318),.10)
add(S,b(18.5),thud(.2,140),.45); add(S,b(19)-.03,whip(.6,300,4500),.34); add(S,b(20.4),thud(.25,100),.4)
add(S,b(21),thud(),.6); add(S,b(21),whip(.8,900,4000),.10); add(S,b(21)+.95,tick(),.4)
add(S,b(24)-.05,whip(),.2); add(S,b(24),thud(.2,130),.4); add(S,b(24.5),thud(.45,72,1),1.25); add(S,b(24.5),tick(),.8); add(S,b(24.5),splash(),.2); add(S,b(24.5)+.02,clink(1900),.12); add(S,b(25.6),thud(.2,150),.35)
add(S,b(27),thud(),.5); add(S,b(27),whip(1.0,900,4000),.12)
add(S,b(31),thud(.35,85),.65); add(S,b(31),grains(.75,90),.26)
add(S,b(32.5),thud(.35,80,1),1.0); add(S,b(32.5),tick(),.7)
for k in range(9): add(S,b(32.5)+.08+k*.055,thud(.09,260,.2),.12)
add(S,b(32.5)+.82,chime(),.10)
add(S,b(35.5),thud(.4,75),.7); add(S,b(35.5),whip(.35),.14); add(S,b(38.5)-.6,riser(.6),.22)
add(S,b(38.5),thud(.8,55),1.5); add(S,b(38.5),bp(nz(int(.35*SR)),150,3000)*np.exp(-tt(.35)*14),.5); add(S,b(38.5)+.02,splash(.5),.3)
add(S,b(40.5),thud(),.5); add(S,b(40.5),chime(1318),.13); add(S,b(40.5)+1.36,thud(.12,300,.3),.25); add(S,T-.32,whip(.3),.3)
m,_=sf.read('../music_track.wav'); m=m[:N].copy(); m/=np.max(np.abs(m)); m*=np.interp(t,[b(37.4),b(37.7),b(38.5)-.01,b(38.5)+.02,T-.12,T],[1,.1,.1,1.15,1,.35])
v,_=sf.read('voice_k.wav'); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=v/np.max(np.abs(v))*.9
e=np.convolve(np.abs(v),np.ones(int(.12*SR))/int(.12*SR),'same'); duck=1-.5*np.clip(e/.05,0,1)
x=v+m*.27*duck+S*.38*(1-.35*np.clip(e/.05,0,1)); x=np.tanh(x*1.1)/np.tanh(1.1); x=x/np.max(np.abs(x))*.93; sf.write('audio_k.wav',x,SR); print('ok',T)
