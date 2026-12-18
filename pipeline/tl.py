import json, subprocess, numpy as np, soundfile as sf
SEG={"en":[(0,2.46),(2.89,6.70),(7.15,10.33),(10.77,15.32),(15.77,20.46),(21.00,24.14),(24.55,30.72),(31.06,36.83)],
     "es":[(0,2.42),(2.70,6.78),(7.05,10.53),(10.82,16.15),(16.44,21.28),(21.73,26.00),(26.26,33.29),(33.52,39.47)]}
SR=44100
for lang,seg in SEG.items():
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{lang}.mp3","-ar",str(SR),"-ac","1",f"{lang}.wav"],check=True)
    a,_=sf.read(f"{lang}.wav")
    lead=[0.15]+[0.3]*7; scenes=[]; spoken=[]; clips=[]
    for i,(s,e) in enumerate(seg):
        s=max(0,s-0.04); e=min(len(a)/SR,e+0.1); clip=a[int(s*SR):int(e*SR)]
        if lang=="en" and i==7:
            import os
            if os.path.exists("end_en.mp3"):
                subprocess.run(["ffmpeg","-y","-loglevel","error","-i","end_en.mp3","-ar",str(SR),"-ac","1","end_en.wav"],check=True)
                b,_=sf.read("end_en.wav"); idx=np.where(np.abs(b)>0.01)[0]; clip=b[max(0,idx[0]-1500):idx[-1]+4000]
        d=len(clip)/SR; tail=1.6 if i==7 else 0.3
        scenes.append(round(lead[i]+d+tail,3)); spoken.append(round(d,3)); clips.append(clip)
    # frame-exact offsets
    off=[];acc=0
    for d in scenes: off.append(acc); acc+=round(d*30)/30
    voice=np.zeros(int(acc*SR)+SR)
    for i,cl in enumerate(clips):
        j=int((off[i]+lead[i])*SR); voice[j:j+len(cl)]+=cl
    sf.write(f"voice_{lang}.wav",voice[:int(acc*SR)],SR)
    json.dump({"scenes":scenes,"spoken":spoken,"lead":lead,"offsets":off,"total":acc},open(f"tl_{lang}.json","w"))
    print(lang,round(acc,2),scenes)
