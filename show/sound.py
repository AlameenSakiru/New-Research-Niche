#!/usr/bin/env python3
"""Make the whole soundtrack from code: babble voices, effects and music. No samples, so nothing to license.
   python3 sound.py events.json out.wav [voice_dir]   (voice_dir may hold real recordings named <line id>.flac/.wav/.mp3)"""
import sys,json,os,subprocess,numpy as np
from scipy.signal import lfilter,butter
SR=44100; R=np.random.default_rng(7); TAU=2*np.pi
def T(d): return np.arange(int(d*SR))/SR
def env(n,a=.005,r=.05):
    e=np.ones(n); A=max(1,int(a*SR)); Q=max(1,int(r*SR)); A=min(A,n); Q=min(Q,n); e[:A]=np.linspace(0,1,A); e[-Q:]*=np.linspace(1,0,Q); return e
def filt(x,f,kind='low',o=2): return lfilter(*butter(o,np.clip(np.array(f)/(SR/2),1e-4,.99),kind),x)
def reson(x,f,bw):
    r=np.exp(-np.pi*bw/SR); return lfilter([1-r],[1,-2*r*np.cos(TAU*f/SR),r*r],x)
def sweep(f): return np.sin(TAU*np.cumsum(f)/SR)
VOW={'a':(780,1250,2600),'e':(520,1850,2500),'i':(320,2250,3000),'o':(480,900,2500),'u':(350,800,2400),'y':(340,2100,2900)}
CH={'DC':(172,1.0,.9),'TX':(112,.86,1),'RI':(400,1.45,.95),'IA':(205,1.05,.95),'OH':(250,1.15,1),'UT':(150,.95,1)}
def syll(p,v,d,k,up=0):
    t=T(d); f0=p*(1+up*t/d+.02*np.sin(TAU*6*t)); ph=np.cumsum(f0)/SR; src=2*(ph%1)-1; src=filt(src,2600)+.02*R.standard_normal(len(t)); y=sum(g*reson(src,F*k,bw) for F,bw,g in zip(VOW[v],(90,120,180),(1.0,.75,.35)))
    return y/ (np.abs(y).max()+1e-9)*env(len(t),.012,.05)
def voice(ev):
    p,k,g=CH.get(ev['who'],(200,1,1)); L=[]; words=ev['s'].split(' '); import re; vs=[]
    for w in words:
        q=re.findall(r'[aeiouy]+',w.lower()) or ['a']; vs+= [(x[0],w) for x in q]
    n=len(ev['syl']); out=np.zeros(int((ev['syl'][-1]-ev['t']+.3)*SR)+1); quest=ev['s'].strip().endswith('?'); loud=ev['s'].isupper()
    for i,(s,(v,w)) in enumerate(zip(ev['syl'],vs)):
        last=i>n-3; q=p*(1+.10*np.sin(i*1.9+len(w))+ (.28*(i/n)**3 if quest else -.12*(i/n)))*(1.12 if loud or w.isupper() and len(w)>1 else 1)
        y=syll(q,v,.135,k,.18 if quest and last else -.05)*g; c=R.standard_normal(int(.014*SR))*.10*env(int(.014*SR),.002,.008); a=int((s-ev['t'])*SR); out[a:a+len(y)]+=y; out[a:a+len(c)]+=c
    return filt(out,7000)*.34
def pluck(f,d,b=.5,bright=.5):
    n=int(SR/f); x=np.zeros(int(d*SR)); x[:n]=R.uniform(-1,1,n); x[:n]=filt(np.tile(x[:n],2),900+5200*bright)[n:]; a=np.zeros(n+2); a[0]=1; a[n]=-.5*(.994); a[n+1]=-.5*(.994); return lfilter([1],a,x)*env(len(x),.001,.04)*b
def marimba(f,d=.5): t=T(d); return (np.sin(TAU*f*t)*np.exp(-t*8)+.35*np.sin(TAU*3.93*f*t)*np.exp(-t*24)+.12*R.standard_normal(len(t))*np.exp(-t*300))*env(len(t),.001,.03)
def bell(f,d=.9): t=T(d); return sum(a*np.sin(TAU*f*m*t)*np.exp(-t*k) for m,a,k in((1,1,5),(2.01,.5,7),(2.98,.3,10),(5.2,.15,16)))*env(len(t),.001,.05)
hz=lambda m:440*2**((m-69)/12)
SC=[0,2,4,7,9,12,14,16,19,21,24,26,28,31]
def fx(e):
    n=e['n']
    if n=='note': return marimba(hz(72+SC[min(e['i'],13)]))*.42
    if n=='step': t=T(.05); return (np.sin(TAU*(700+R.uniform(-90,90))*t)*np.exp(-t*90)+.3*R.standard_normal(len(t))*np.exp(-t*260))*.16
    if n=='ding': return bell(1320)*.2
    if n=='buzz': t=T(.34); return filt(np.sign(np.sin(TAU*116*t))+np.sign(np.sin(TAU*123*t)),1500)*env(len(t),.004,.06)*.11
    if n=='whistle': d=e.get('d',1); t=T(d); return sweep(1500*(.24)**(t/d)*(1+.018*np.sin(TAU*7*t)))*env(len(t),.03,.12)*.2
    if n=='creak': 
        x=np.zeros(int(.5*SR)); 
        for i in range(9): a=int((.05*i+.004*i*i*.4)*SR); y=pluck(150+i*14,.05,.6,.9); x[a:a+len(y)]+=y[:max(0,len(x)-a)]
        return filt(x,(180,2600),'band')*.8
    if n=='splash':
        t=T(1.5); nz=R.standard_normal(len(t)); return (filt(nz,1500)*np.exp(-t*7)*1.1+filt(nz,(3500,9000),'band')*np.exp(-t*2.6)*(1-np.exp(-t*18))*.42+np.sin(TAU*np.cumsum(90*np.exp(-t*5)+38)/SR)*np.exp(-t*5)*.8)*env(len(t),.002,.3)*.42
    if n=='gulp': t=T(.22); return sweep(np.where(t<.1,430-2600*t,170+1900*(t-.1)))*env(len(t),.01,.06)*.3
    if n=='blub': t=T(.16); return sweep(240+2600*t)*env(len(t),.01,.05)*.32
    if n=='rumble': d=e.get('d',1); t=T(d); return filt(R.standard_normal(len(t)),95,o=3)*env(len(t),.12,.3)*(1+.5*np.sin(TAU*11*t))*2.4
    if n=='ow':
        x=np.zeros(int(1.2*SR)); 
        for i in range(5): y=syll(520-18*i,'a',.13,1.3,-.35); a=int(i*.21*SR); x[a:a+len(y)]+=y
        return x*.2
    if n=='rewind': d=e['d']; t=T(d); return (sweep(900+700*np.sin(TAU*9*t)+1500*t/d)*.35+filt(R.standard_normal(len(t)),(1200,5000),'band')*.5)*(np.sin(TAU*19*t)>-.2)*env(len(t),.01,.05)*.2
    if n=='stop': t=T(.5); return sweep(520*np.exp(-t*4))*env(len(t),.004,.2)*.2
    if n=='title':
        x=np.zeros(int(2.4*SR)); 
        for s,ns,d in((0,(60,64,67,72),.16),(.2,(60,64,67,72),.16),(.4,(65,69,72,77),.3),(.72,(67,71,74,79,83),1.3)):
            t=T(d); y=sum(filt(2*((hz(m)*t)%1)-1+2*((hz(m)*1.006*t)%1)-1,2400) for m in ns)*env(len(t),.012,min(.5,d*.6))*.055; a=int(s*SR); x[a:a+len(y)]+=y
        t=T(1.2); a=int(.72*SR); y=filt(R.standard_normal(len(t)),5000,'high')*np.exp(-t*4)*.12; x[a:a+len(y)]+=y; return x
    return np.zeros(1)
def music(dur,bpm=112):
    b=60/bpm; bars=8; L=int(bars*4*b*SR); x=np.zeros(L+SR*2)
    def add(y,t,g): a=int(t*SR); x[a:a+len(y)]+=y*g
    CHD=[(48,(60,63,67)),(48,(60,63,67)),(53,(60,65,68)),(43,(59,62,67)),(48,(60,63,67)),(56,(60,63,68)),(53,(60,65,68)),(43,(59,62,65))]
    MEL=[(0,72),(.5,75),(1,79),(1.75,78),(2,79),(3,75),(4,74),(4.5,72),(5,75),(6,72),(8,77),(8.5,80),(9,84),(9.75,83),(10,84),(11,80),(12,79),(12.5,77),(13,74),(14,71),(16,72),(16.5,75),(17,79),(17.75,78),(18,79),(19,84),(20,80),(20.5,79),(21,75),(22,72),(24,77),(24.5,75),(25,74),(25.5,72),(26,71),(26.5,74),(27,79),(28,72),(29,67),(30,72)]
    for i,(r,c) in enumerate(CHD):
        B=i*4*b
        for q,m in((0,r),(1,r+7),(2,r),(3,r+7)): add(pluck(hz(m),.45,.9,.25),B+q*b,.55)
        for q in(.5,1.5,2.5,3.5): [add(pluck(hz(m),.22,.6,.6),B+q*b+.004*j,.26) for j,m in enumerate(c)]
        for q in np.arange(0,4,.5): t=T(.05); add(filt(R.standard_normal(len(t)),6000,'high')*np.exp(-t*90),B+q*b,.05 if q%1 else .085)
        for q in(1,3): t=T(.09); add(np.sin(TAU*1050*t)*np.exp(-t*60),B+q*b,.10)
    for q,m in MEL: t=T(.3); f=hz(m); add(filt(np.sign(np.sin(TAU*f*t))*.5+np.sin(TAU*f*t),1700)*np.exp(-t*6)*env(len(t),.01,.05),q*b,.15)
    y=x[:L]; y[:SR*2]+=x[L:L+SR*2]; return np.tile(y,int(dur*SR/L)+2)[:int(dur*SR)]
def load(p): r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(r,np.float32).astype(float)
def main():
    d=json.load(open(sys.argv[1])); vd=sys.argv[3] if len(sys.argv)>3 else None; N=int((d['end']+.4)*SR); dry=np.zeros(N); vo=np.zeros(N)
    for e in d['events']:
        if e['n']=='music': continue
        tgt=dry
        if e['n']=='voice':
            tgt=vo; real=[os.path.join(vd,f"{e['id']}{x}") for x in('.flac','.wav','.mp3','.m4a') if vd and os.path.exists(os.path.join(vd,f"{e['id']}{x}"))]
            y=load(real[0])*.9 if real else voice(e)
        else: y=fx(e)
        a=int(e['t']*SR); y=y[:max(0,N-a)]; tgt[a:a+len(y)]+=y
    m=music(d['end']+.4); g=np.ones(N)
    for a,b in d['quiet']: g[int(a*SR):int(b*SR)]=0
    duck=lfilter([1-.9997],[1,-.9997],(np.abs(vo)>.004).astype(float)); m=m[:N]*filt(g,8,o=1)*(1-.62*np.clip(duck*1.6,0,1))*.42
    x=dry+vo*1.25+m; x=np.tanh(x*1.15)/np.tanh(1.15); st=np.stack([x,np.concatenate([np.zeros(200),x[:-200]])*.35+x*.65],1); st/=np.abs(st).max()/.93
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000',sys.argv[2]],input=st.astype(np.float32).tobytes(),check=True)
if __name__=='__main__': main()
