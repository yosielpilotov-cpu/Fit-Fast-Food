import json, subprocess, numpy as np, soundfile as sf
SEG={"en":[(0.05,3.65),(3.99,9.77),(10.08,15.01),(15.39,19.15),(19.5,21.17),(21.64,26.92),(27.27,31.3)]}  # Label Decoder #3 (protein bar)
SR=44100
for lang,seg in SEG.items():
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{lang}.mp3","-ar",str(SR),"-ac","1",f"{lang}.wav"],check=True)
    a,_=sf.read(f"{lang}.wav")
    lead=[0.15]+[0.3]*(len(seg)-1); scenes=[]; spoken=[]; clips=[]
    for i,(s,e) in enumerate(seg):
        s=max(0,s-0.04); e=min(len(a)/SR,e+0.1); clip=a[int(s*SR):int(e*SR)]
        if False:
            import os
            if os.path.exists("end_en.mp3"):
                subprocess.run(["ffmpeg","-y","-loglevel","error","-i","end_en.mp3","-ar",str(SR),"-ac","1","end_en.wav"],check=True)
                b,_=sf.read("end_en.wav"); idx=np.where(np.abs(b)>0.01)[0]; clip=b[max(0,idx[0]-1500):idx[-1]+4000]
        d=len(clip)/SR; tail=2.6 if i==len(seg)-1 else 0.3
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
