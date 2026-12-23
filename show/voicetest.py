#!/usr/bin/env python3
"""python3 voicetest.py "../videos/video 1" out.mp4 "VERSION A=test A" "VERSION B=test B" """
import sys,os,json,subprocess,tempfile,numpy as np; import voices as v
folder,out,V=sys.argv[1],sys.argv[2],[a.split('=') for a in sys.argv[3:]]; SR=48000; K={'D.C.':'DC','CALIFORNIA':'CA','RHODE ISLAND':'RI','TEXAS':'TX'}; L={l['id']:l for l in v.lines(folder)}; t=.9; plan=dict(lines=[],versions=[]); clips=[]
for name,d in V:
    plan['versions'].append(dict(name=name,a=t-.9 if clips else 0)); 
    for i in sorted(int(f[:-4]) for f in os.listdir(f'{folder}/voices/{d}') if f.endswith('.wav')):
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{folder}/voices/{d}/{i}.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); x=x/(np.sqrt((x[np.abs(x)>.02]**2).mean())+1e-6)*.13; x=np.tanh(x*1.6)/1.6
        n=SR//30; env=[float(np.sqrt((x[j:j+n]**2).mean())/.16) for j in range(0,len(x),n)]; plan['lines'].append(dict(k=K[L[i]['who']],s=L[i]['text'],a=round(t,3),d=round(len(x)/SR,3),env=env)); clips.append((t,x)); t+=len(x)/SR+(.75 if L[i]['who']=='D.C.' else .55)
    t+=1.1
plan['end']=t; y=np.zeros(int(t*SR)+SR,np.float32)
for a,x in clips: p=int(a*SR); y[p:p+len(x)]+=x
tmp=tempfile.mkdtemp(); plan['wav']=tmp+'/a.wav'; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-16:TP=-1.5',plan['wav']],input=y.tobytes(),check=True); json.dump(plan,open(tmp+'/p.json','w')); subprocess.run(['node','voicetest.js',tmp+'/p.json',out],check=True); print(round(t,1),'seconds')
