# Label Decoder #5: voice_ld5.wav + approved music (110 BPM, starts on a beat) + material sounds on the exact hit -> audio_k.wav
import numpy as np, soundfile as sf, json
SR=44100; B=60/110; T=json.load(open('data_ld5.json'))['total']; N=int(T*SR); t=np.arange(N)/SR; rng=np.random.default_rng(3)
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
def plip(): u=tt(.25); return np.sin(2*np.pi*(700*u+900*(1-np.exp(-u*30))/30))*np.exp(-u*18)
b=lambda k:k*B; S=np.zeros(N)
add(S,0,thud(.3,90,.3),.3)                                                     # hook
add(S,b(7)-.1,whip(.4,400,4000),.2); add(S,b(7)+.35,whip(.5,300,3500),.18); add(S,b(7)+.95,thud(.3,100),.5)   # hop + spin + land
add(S,b(11)-.12,whip(),.16); add(S,b(11),thud(.45,70,1),.9); add(S,b(11),tick(),.6); add(S,b(11)+.05,clink(2400),.08)   # HIT 1
add(S,b(17),thud(.2,130),.35)
for i in range(5): add(S,b(17)+.55+i*.14+.35,clink(1500+i*180),.12); add(S,b(17)+.55+i*.14+.35,thud(.08,300,.2),.15)   # claws close
add(S,b(23),thud(.45,72,1),1.0); add(S,b(23)+.08,clink(2100),.16); add(S,b(23)+.1,grains(.5,20),.2)   # HIT 2 vial + tablets
add(S,b(29),thud(.2,130),.35); add(S,b(29)+.2,whip(.4,500,4000),.12); add(S,b(29)+1.5,plip(),.35); add(S,b(29)+1.55,chime(1318),.07)
add(S,b(36),tick(),.5); add(S,b(36),whip(.9,900,4000),.1)
add(S,b(39),thud(.45,75,1),.95); add(S,b(39),tick(),.6)                     # HIT 3
for i in range(14): add(S,b(39)+.8+i*.12+.25,thud(.07,280+20*(i%4),.1),.1)   # nibbles
add(S,b(45),thud(.3,90),.5); add(S,b(45),whip(.35),.14); add(S,b(48)-.6,riser(.6),.22)
add(S,b(48),thud(.8,55),1.5); add(S,b(48),bp(nz(int(.35*SR)),150,3000)*np.exp(-tt(.35)*14),.5); add(S,b(48)+.02,splash(.5),.3)   # HIT 4 slam
add(S,b(50),thud(),.45); add(S,b(50),chime(1318),.12); add(S,b(50)+1.6,thud(.12,300,.3),.2); add(S,T-.32,whip(.3),.28)
m,_=sf.read('../music_track.wav'); m=m[:N].copy(); m/=np.max(np.abs(m)); m*=np.interp(t,[b(46.9),b(47.2),b(48)-.01,b(48)+.02,T-.12,T],[1,.1,.1,1.15,1,.35])
v,_=sf.read('voice_ld5.wav'); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=v/np.max(np.abs(v))*.9
e=np.convolve(np.abs(v),np.ones(int(.12*SR))/int(.12*SR),'same'); duck=1-.5*np.clip(e/.05,0,1)
x=v+m*.27*duck+S*.38*(1-.35*np.clip(e/.05,0,1)); x=np.tanh(x*1.1)/np.tanh(1.1); x=x/np.max(np.abs(x))*.93; sf.write('audio_ld5.wav',x,SR); print('ok',T)
