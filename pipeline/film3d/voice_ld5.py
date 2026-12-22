# Label Decoder #5: cut the take into phrases, put each phrase's key word on the 110 BPM grid with 0.3-0.5 s of air
# between phrases (calmer pace, STYLE.md). Writes voice_ld5.wav + data_ld5.json (caption pages, keywords, phrase times).
import json, subprocess, numpy as np, soundfile as sf
B=60/110; SR=44100
W=json.load(open('words_ld5.json'))   # [text, start, end] from the ElevenLabs word timestamps
# (take start, take end, anchor word, min beat for the anchor) -- start/end from silencedetect -40 dB
P=[(0.08,3.62,'This',0.25),(3.98,4.78,'Flip',7),(5.20,7.75,'Calcium',11),(8.03,10.84,'grabs',17),(11.10,13.70,'Doctors',23),
   (14.02,17.30,'dressing,',28),(17.58,18.90,'xanthan',35),(19.20,21.80,'thickener',38),(22.07,23.10,'know',44),(23.26,24.06,'eat',46.5),(24.33,28.75,'Fit',49)]
AIR=.32
subprocess.run("ffmpeg -y -loglevel error -i voice_ld5.mp3 -ar 44100 -ac 1 voice_raw.wav",shell=True,check=True)
a,_=sf.read('voice_raw.wav'); out=[]; prev=-9; pages=[]; phr=[]
for s,e,anc,mb in P:
    ws=[w for w in W if s-.02<=w[1]<e]; an=[w for w in ws if w[0]==anc][0][1]
    b=mb
    while b*B-(an-s)<prev+AIR: b+=.5          # half-beat steps until there is air before the phrase
    off=b*B-an; out.append((s,e,off)); prev=e+off; phr.append([round(s+off,3),round(e+off,3),b])
    mw=[]
    for w in ws:   # letters spoken one by one (E. D. T. A.) become one caption word
        if len(w[0].strip('.?'))==1 and w[0]!='a' and mw and mw[-1][2]: mw[-1][0]+=w[0].strip('.?'); mw[-1][3]=w[0][-1]
        else: mw.append([w[0].strip('.?') if len(w[0].strip('.?'))==1 and w[0]!='a' else w[0],w[1],len(w[0].strip('.?'))==1 and w[0]!='a',''])
    pages.append([" ".join(m[0]+(m[3] if m[3]=='?' else '') for m in mw),[round(m[1]+off,3) for m in mw],round(e+off+.9,3)])
    print(f"{anc:10s} beat {b:5.1f}  {s+off:6.2f}-{e+off:6.2f}")
TOT=round((phr[-1][1]+1.7)/B)*B   # hold the end card ~1.7 s after the last word
v=np.zeros(int(TOT*SR))
for s,e,off in out:
    c=a[int(s*SR):int(e*SR)].copy(); f=int(.01*SR); c[:f]*=np.linspace(0,1,f); c[-f:]*=np.linspace(1,0,f); j=int((s+off)*SR); v[j:j+len(c)]+=c[:len(v)-j]
for p,q in zip(pages,pages[1:]): p[2]=min(p[2],q[1][0]-.02)
# the hook's caption is the on-screen headline; the end line is the end card itself
pages=pages[1:-1]
keys="FLIP CALCIUM DISODIUM EDTA METALS RANCID DOCTORS LEAD TINY FDA XANTHAN GUM THICKENER BACTERIA SUGAR".split()
sf.write('voice_ld5.wav',v,SR); json.dump(dict(pages=pages,keys=keys,total=TOT,phrases=phr),open('data_ld5.json','w'),indent=0)
print('total',round(TOT,2),'beats',round(TOT/B,1))
