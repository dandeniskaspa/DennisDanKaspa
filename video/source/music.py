import numpy as np,json,sys,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100;DUR=51.0;N=int(SR*DUR);rng=np.random.default_rng(7)
def bus():return np.zeros((N+SR*4,2))
def T(d):return np.arange(int(d*SR))/SR
def put(b,x,t,g=1,pan=0):
  i=int(t*SR)
  if i<0 or i>=N:return
  if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
  n=min(len(x),len(b)-i);b[i:i+n]+=x[:n]*g
def filt(x,f,k='low',o=2):return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x,axis=0)
mf=lambda m:440*2**((m-69)/12)
def saw(f,t,ph=0):
  x=np.zeros_like(t)
  for h in range(1,int(min(24,9000/f))+1):x+=np.sin(2*np.pi*f*h*t+ph*h)/h
  return x*.6
def kick():
  t=T(.32);f=48+150*np.exp(-t*38);return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9))+.25*rng.normal(size=len(t))*np.exp(-t*400)
def clap():
  t=T(.28);n=filt(rng.normal(size=len(t)),[900,5200],'band');e=sum(np.where(t>=d,np.exp(-(t-d)*90),0) for d in(0,.011,.022))+.9*np.where(t>.03,np.exp(-(t-.03)*18),0);return n*e*.8
def hat(o=False):
  t=T(.22 if o else .06);return filt(rng.normal(size=len(t)),7500,'high')*np.exp(-t*(16 if o else 75))*.5
def bass(m,d):
  t=T(d);f=mf(m);x=saw(f,t)+.7*np.sin(2*np.pi*f*t);lo=filt(x,350);hi=filt(x,1500);e=np.exp(-t*14)
  return np.tanh(1.5*(lo*(1-e)+hi*e))*np.minimum(1,(d-t)*60)*np.minimum(1,t*400)*.7
def stab(ns,d,br=2600):
  t=T(d);out=np.zeros((len(t),2))
  for m in ns:
    for j,dt in enumerate((-.09,-.03,.04,.1)):
      s=saw(mf(m+dt),t,j*1.7);out[:,j%2]+=s
  e=np.exp(-t*7);w=filt(out,br);d2=filt(out,700);return (w*e[:,None]+d2*(1-e[:,None])*.6)*(np.exp(-t*3.2)*np.minimum(1,t*300)*np.minimum(1,(d-t)*50))[:,None]*.13
def mar(m,d=.5):
  t=T(d);f=mf(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.45*np.sin(2*np.pi*f*4*t)*np.exp(-t*22)+.15*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*50))*.55
def whis(m,d,p=None):
  t=T(d);f=np.full(len(t),mf(m));
  if p:f=mf(m)+(mf(p)-mf(m))*np.exp(-t*30)
  f=f*(1+.007*np.sin(2*np.pi*5.8*t)*np.minimum(1,t*5));ph=2*np.pi*np.cumsum(f)/SR
  return (np.sin(ph)+.12*np.sin(2*ph)+.03*rng.normal(size=len(t)))*np.minimum(1,t*50)*np.minimum(1,(d-t)*20)*.32
drums,mus,lead,sfx=bus(),bus(),bus(),bus()
CH=[([60,64,67,72],36),([59,62,67,71],43-12+0),([57,60,64,69],33),([57,60,65,69],41-12)]
K,C,Hc,Ho=kick(),clap(),hat(),hat(True)
B=.5
MEL=[[(0,76),(.75,79),(1.5,81),(2,79),(3,76),(3.5,74)],[(0,74),(.75,76),(1.5,79),(2.5,74),(3,71)],[(0,72),(.75,76),(1.5,81),(2,79),(3,76),(3.5,72)],[(0,69),(.75,72),(1.5,77),(2,76),(2.5,74),(3,72),(3.5,74)]]
kt=[]
for bar in range(0,25):
  t0=bar*2;ch,bs=CH[(bar-2)%4]
  hook=bar<2;brk=bar in(19,20);full=not hook and not brk;last=bar==24
  if hook:
    for i in range(8):put(mus,mar(ch[[0,2,1,3,2,1,3,2][i]]+12,.3),t0+i*.25,.5,(-.4,.4)[i%2])
    for i in range(4):put(drums,Hc,t0+i*.5,.7)
    if bar==1:
      for i in range(8):put(drums,C,t0+1+i*.125,.12+.06*i)
      put(drums,K,t0,.8);put(drums,K,t0+.5,.8)
    continue
  if last:
    put(mus,stab(CH[0][0]+[84],2.0,4500),t0,2.4);put(mus,bass(36,.5),t0,.8);put(drums,K,t0,1);put(drums,C,t0,.6)
    for i,m in enumerate((72,76,79,84,88)):put(lead,mar(m,1.2),t0+i*.07,.6,(i-2)*.2)
    continue
  for b in range(4):
    t=t0+b*B
    if full or b==0:put(drums,K,t,.95);kt.append(t)
    if b%2==1:put(drums,C,t,.62 if full else .4)
    if full:put(drums,Ho,t+.25,.4,.25)
    for q in range(4):put(drums,Hc,t+q*.125,(.35,.18,.3,.22)[q]*(1 if full else .5),-.25)
  if bar in(4,10,16,18,21):
    for i in range(4):put(drums,C,t0+1.5+i*.125,.25+.1*i)
  if full:
    for i,(p,o,d) in enumerate([(0,0,.3),(.75,0,.2),(1.25,12,.15),(1.5,0,.2),(2.25,0,.2),(2.75,12,.15),(3,7,.2),(3.5,12,.2)]):put(mus,bass(bs+o,d*1.15),t0+p*B,.55)
  else:put(mus,bass(bs,1.7),t0,.45)
  for p in ((0,1,1.75,2.5,3.25) if full else (0,2)):put(mus,stab([c for c in ch],.42 if full else 1),t0+p*B,1.0 if full else .8)
  if bar>=5 and bar<17:
    sec=((bar-5)//2)%3
    for p,m in MEL[(bar-2)%4]:
      if sec!=1:put(lead,mar(m,.5),t0+p*B,.55,.2)
      if sec!=0:put(lead,whis(m,.3,m-3),t0+p*B,.5,-.15)
  elif full:
    for p,m in MEL[(bar-2)%4]:put(lead,mar(m,.5),t0+p*B,.5,.2);put(lead,whis(m,.33,m-3),t0+p*B,.55,-.15);put(lead,mar(m+12,.3),t0+p*B,.2)
  else:
    for i in range(8):put(lead,mar(ch[[0,1,2,3,2,1,2,3][i]]+12,.4),t0+i*.25,.45,(-.5,.5)[i%2])
# sidechain
sc=np.ones(len(mus))
for t in kt:
  i=int(t*SR);n=int(.22*SR);sc[i:i+n]=np.minimum(sc[i:i+n],.35+.65*np.linspace(0,1,n)**1.3)
mus*=sc[:,None];lead*=(.6+.4*sc)[:,None]
# ---- sfx
def whoosh(d=.5,up=True):
  t=T(d);n=rng.normal(size=len(t));o=np.zeros_like(t);u=t/d
  for i,f in enumerate(np.geomspace(300,6000,9)):
    c=np.exp(-((u if up else 1-u)-(i/8))**2*22);o+=filt(n,[f*.75,f*1.3],'band')*c
  return o*np.sin(np.pi*u)**.8*1.3
def boing(f=220,d=.42):
  t=T(d);ff=f*(1+1.3*np.minimum(1,t*5))*(1+.09*np.sin(2*np.pi*19*t)*np.exp(-t*4));ph=2*np.pi*np.cumsum(ff)/SR;return (np.sin(ph)+.3*np.sin(2*ph))*np.exp(-t*6.5)*np.minimum(1,t*200)*.5
def pop(f=600):
  t=T(.09);return np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.minimum(1,t*18)))/SR)*np.exp(-t*42)*.7
def thud():
  t=T(.2);return np.sin(2*np.pi*np.cumsum(70+90*np.exp(-t*40))/SR)*np.exp(-t*20)*.8+filt(rng.normal(size=len(t)),900)*np.exp(-t*60)*.6
def impact():
  t=T(1.6);return np.sin(2*np.pi*np.cumsum(38+80*np.exp(-t*14))/SR)*np.exp(-t*3.2)*.9+filt(rng.normal(size=len(t)),[300,7000],'band')*np.exp(-t*4.5)*.5
def ding(m=88):
  t=T(.9);f=mf(m);return sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t*dd) for a,h,dd in((.5,1,5),(.22,2.76,9),(.1,5.4,16)))
def riser(d):
  t=T(d);n=rng.normal(size=len(t));o=np.zeros_like(t)
  for i,f in enumerate(np.geomspace(400,9000,10)):o+=filt(n,[f*.8,f*1.25],'band')*np.exp(-((t/d)-(i/9))**2*18)
  return o*(t/d)**2*1.1
S={'whoosh':whoosh(),'whooshd':whoosh(.45,False),'thud':thud(),'impact':impact(),'tick':pop(1500)*.35}
for e in json.load(open('events.json')):
  n=e['n'];t=e['t'];g=e.get('g',1);p=e.get('p',0)
  x=boing(p or 220) if n=='boing' else pop(p or 600) if n=='pop' else ding(p or 88) if n=='ding' else riser(e['d']) if n=='riser' else S[n]
  put(sfx,x,t,g*.5,e.get('pan',0))
  if n=='riser':pass
# ---- robot voices
VO={'head':(5,0),'doc':(-4,1),'cal':(0,2),'env':(3,3),'gls':(-7,4),'pen':(8,5)}
voice=bus();envs={k:[0]*int(30*DUR) for k in VO}
real=os.path.exists('voice/voice.json')
def syl(m,d,v):
  t=T(d);f=mf(m)*(1+.12*np.sin(np.pi*t/d));x=saw(mf(m),t)+.5*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))
  a={0:(750,1250),1:(420,2100),2:(330,2500),3:(480,950),4:(340,800)}[v]
  y=sum(filt(x,[q*.85,q*1.18],'band') for q in a)
  return y*np.sin(np.pi*np.minimum(1,t/d))**.6*(1+.25*np.sin(2*np.pi*70*t))*.8
if not real:
  for L in json.load(open('lines.json')):
    pit=57+VO[L['k']][0];t=L['t']
    for w in L['words']:
      n=max(1,round(len(w)/2.4))
      for i in range(n):put(voice,syl(pit+int(rng.integers(-2,5)),.095,int(rng.integers(0,5))),t,.8);t+=.105
      t+=.045
      if w[-1] in '.?,':t+=.12
if real:
  for v in json.load(open('voice/voice.json')):
    r,x=wavfile.read('voice/'+v['f']);x=x.astype(float);x/=np.abs(x).max()+1e-9
    put(voice,x,v['t'],v.get('g',.9))
amp=np.abs(voice).max(1);fr=SR//30
sm=np.array([amp[i*fr:(i+1)*fr].max() for i in range(int(30*DUR))])
sm=np.clip(sm/(np.percentile(sm[sm>.01],85) if (sm>.01).any() else 1),0,1)
json.dump([round(float(a),3) for a in sm],open('talk.json','w'))
# duck
g=np.convolve(np.repeat(sm>.05,fr).astype(float),np.ones(int(.18*SR))/int(.18*SR),'same');g=np.pad(np.minimum(1,g*1.5),(0,len(mus)-len(g)))
duck=1-g*(.62 if real else .35)
ir=rng.normal(size=(int(1.3*SR),2))*np.exp(-np.arange(int(1.3*SR))/SR*4.5)[:,None];ir=filt(ir,[300,6000],'band');ir/=np.sqrt((ir**2).sum(0))
rv=lambda x,a:x+a*fftconvolve(x,ir,axes=0)[:len(x)]
M=(drums*.7+rv(mus,.18)*.8+rv(lead,.3)*.75)*duck[:,None]+rv(sfx,.15)*.75*(1-g*.3)[:,None]+rv(voice,.05)*(1.0 if real else .55)
M=M[:int(50*SR)];M=filt(M,32,'high');M-=.55*filt(M,130,'low',1);M+=.35*filt(M,2500,'high',1);M/=np.percentile(np.abs(M),99.7);M=np.tanh(M*.95)*.89
n=int(.5*SR);M[-n:]*=np.linspace(1,0,n)[:,None]
wavfile.write('mix.wav',SR,(M*32767).astype(np.int16));print('rms',M.std(),'peak',np.abs(M).max())
