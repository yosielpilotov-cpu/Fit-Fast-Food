# cut the narration into phrases and put each key word on the 110 BPM grid; writes voice_k.wav + data_k.json
import json, subprocess, numpy as np, soundfile as sf
B=60/110; SR=44100; TOTAL=50*B
P=[ # (start, end, anchor second in the take, beat, words[(text, take second)])
 (0.10,1.66,0.13,0.15,[("Most",.16),("coffee",.46),("creamers?",.78)]),
 (1.74,2.80,1.80,3,[("Zero",1.80),("cream.",2.13)]),
 (2.96,4.52,3.02,5,[("So",3.02),("what",3.40),("are",3.54),("you",3.66),("pouring?",3.82)]),
 (4.56,5.84,5.10,9,[("Usually",4.62),("water.",5.10)]),
 (5.90,6.62,5.97,10.5,[("Sugar.",5.97)]),
 (6.66,8.05,7.02,12.5,[("And",6.70),("vegetable",7.02),("oil.",7.50)]),
 (8.12,10.12,9.10,16.5,[("The",8.20),("label",8.32),("says",8.70),("non-dairy.",9.10)]),
 (10.17,11.24,10.46,19,[("But",10.22),("flip",10.46),("it.",10.78)]),
 (11.28,12.72,11.34,21,[("Sodium",11.34),("caseinate?",11.82)]),
 (12.75,14.22,13.10,24.5,[("That's",12.78),("a",12.98),("milk",13.10),("protein!",13.42)]),
 (14.34,16.54,14.54,27,[("And",14.40),("dipotassium",14.54),("phosphate?",15.50)]),
 (16.55,18.98,16.70,31,[("A",16.57),("mineral",16.70),("salt",17.10),("that",17.34),("helps",17.50),("stop",17.74),("the",18.02),("curdling.",18.14)]),
 (18.99,20.29,19.04,35.5,[]), (20.29,21.26,20.33,38.5,[]), (21.40,25.36,21.47,40.7,[])]
subprocess.run("ffmpeg -y -loglevel error -i voice_k.mp3 -ar 44100 -ac 1 voice_raw.wav",shell=True,check=True)
a,_=sf.read('voice_raw.wav'); v=np.zeros(int(TOTAL*SR)); pages=[]
for i,(s,e,an,b,ws) in enumerate(P):
    at=b*B+(s-an); c=a[int(s*SR):int(e*SR)].copy(); f=int(.012*SR); c[:f]*=np.linspace(0,1,f); c[-f:]*=np.linspace(1,0,f)
    j=int(at*SR)
    if j<0: c=c[-j:]; j=0
    v[j:j+len(c)]+=c[:len(v)-j]; print(i,round(at,2),round(at+e-s,2),'cut before' if i and at<prev-.02 else ''); prev=at+e-s
    if ws:
        gs=[ws] if len(ws)<8 else [ws[:3],ws[3:]]
        for k,g in enumerate(gs): pages.append([" ".join(w for w,_ in g),[max(0,round(b*B+t-an,3)) for _,t in g],99])
for p,q in zip(pages,pages[1:]): p[2]=min(q[1][0],p[1][-1]+1.1)
pages[-1][2]=35.5*B
keys="CREAMERS ZERO CREAM POURING WATER SUGAR VEGETABLE OIL NON-DAIRY FLIP SODIUM CASEINATE MILK PROTEIN DIPOTASSIUM PHOSPHATE MINERAL SALT CURDLING".split()
sf.write('voice_k.wav',v,SR); json.dump(dict(pages=pages,keys=keys,total=TOTAL),open('data_k.json','w'))
