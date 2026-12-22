import numpy as np,json,wave
sr=48000;N=20*sr;rng=np.random.default_rng(3)
M=np.zeros((N,2));F=np.zeros((N,2))
def add(b,x,t,g=1,p=0):
    i=int(t*sr)
    if i>=N or i<0:return
    x=x[:N-i]*g;b[i:i+len(x),0]+=x*np.cos((p+1)*np.pi/4)*1.2;b[i:i+len(x),1]+=x*np.sin((p+1)*np.pi/4)*1.2
T=lambda d:np.arange(int(d*sr))/sr
f=lambda m:440*2**((m-69)/12)
def filt(x,lo,hi):
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X/(1+(q/hi)**4)*(1-1/(1+(q/max(lo,1))**4)),len(x))
def mar(m,d=.7):t=T(d);w=f(m);return (np.sin(2*np.pi*w*t)*np.exp(-t*7)+.35*np.sin(2*np.pi*w*4*t)*np.exp(-t*22)+.12*np.sin(2*np.pi*w*9.2*t)*np.exp(-t*50))*np.minimum(1,t/.002)
def bell(m,d=1.6):t=T(d);w=f(m);return sum(a*np.sin(2*np.pi*w*k*t)*np.exp(-t*c) for k,a,c in((1,1,3),(2.76,.4,6),(5.4,.2,11)))*np.minimum(1,t/.002)
def bass(m,d=.42):t=T(d);w=f(m);return np.tanh(1.6*(np.sin(2*np.pi*w*t)+.35*np.sin(4*np.pi*w*t)))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.06)*np.exp(-t*2)
def pad(ms,d):
    t=T(d);x=sum(np.sin(2*np.pi*f(m)*dt*t+k)/(h**1.6) *1 if 0 else np.sin(2*np.pi*f(m)*dt*h*t+k)/(h**1.6) for m in ms for k,dt in enumerate((.997,1.003)) for h in(1,2,3));return x*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.25)
def kick():t=T(.32);return np.sin(2*np.pi*(48*t+75/28*(1-np.exp(-t*28))))*np.exp(-t*11)
def nz(d,lo,hi,c):t=T(d);return filt(rng.standard_normal(len(t)),lo,hi)*np.exp(-t*c)
def clap():return nz(.2,900,6500,24)
def shk():return nz(.09,6500,14000,45)
def whoosh(d=.55,lo=300,hi=5000):t=T(d);return filt(rng.standard_normal(len(t)),lo,hi)*np.sin(np.pi*t/d)**2.5
ch=[(50,(62,66,69,73)),(47,(59,62,66,69)),(43,(59,62,67,71)),(45,(61,64,69,71))]
mel=[0,2,3,1,2,3,0,2]
drums=lambda t:(t<2.7) or (6<=t<10.75) or (11.5<=t<16.4) or (17<=t<19)
for b in range(40):
    t=b*.5;bar=int(t//2);root,c=ch[bar%4]
    if t>=19: continue
    if b%4==0:add(M,pad(c,2.05),t,.022)
    full=drums(t)
    if full:
        add(M,kick(),t,.5)
        if b%2:add(M,clap(),t,.2,.1)
        add(M,bass(root-12),t,.24);add(M,bass(root-12 if b%2 else root),t+.25,.17)
    else:add(M,bass(root-12,.45),t,.17)
    for k in range(4):
        if full:add(M,shk(),t+k*.125,.13 if k%2 else .07,.4)
    for k in range(2):
        n=c[mel[(b*2+k)%8]]+12
        add(M,mar(n),t+k*.25,.17,-.35 if k else .35);add(M,mar(n),t+k*.25+.375,.05,.7 if k else -.7)
# final chord
for i,m in enumerate((50,62,66,69,74,78)):add(M,bell(m+12 if i else m,1.2),19+i*.012,.09)
add(M,kick(),19,.5)
# --- fx
hits=sorted(json.load(open('hits.json')),key=lambda h:h[0]);last=-1;n=0
def clack(p):t=T(.09);w=1500*p;return (np.sin(2*np.pi*w*t)*np.exp(-t*75)+.5*np.sin(2*np.pi*w*2.31*t)*np.exp(-t*110)+.35*nz(.09,1500,8000,140))
for h in hits:
    if h[0]-last<.018 or 2.85<h[0]<11:continue
    last=h[0];n+=1;add(F,clack(rng.uniform(.75,1.35)),h[0],min(.22,.012*h[1]),np.clip(h[2]/6,-.8,.8))
def thud(g=1):t=T(.4);return np.sin(2*np.pi*(58*t+60/30*(1-np.exp(-t*30))))*np.exp(-t*10)+.4*nz(.4,200,2500,40)
def tick(w=2200):t=T(.04);return np.sin(2*np.pi*w*t)*np.exp(-t*160)+.5*nz(.04,2000,9000,180)
def pop(a=420,b=900):t=T(.12);return np.sin(2*np.pi*(a*t+(b-a)*t*t/.24))*np.exp(-t*22)*np.minimum(1,t/.003)
add(F,whoosh(.5),2.7,.35);add(F,whoosh(.45),2.95,.3)
for i in range(5):
    e=3.85+i*.13;k=3.1
    add(F,tick(1700+i*90),e-.12,.22,-.5+i*.25)
for i in range(16):add(F,tick(1300),3.1+i*.055,.08)
add(F,thud(),4.5,.75);add(F,whoosh(.75,400,7000),5.55,.5)
for i in range(8):add(F,pop(380+45*i,700+80*i),6.22+i*.13,.13,(i%3-1)*.4)
add(F,bell(86),6.5,.07);add(F,whoosh(.4),7.75,.28,.3);add(F,whoosh(.4),9.0,.28,.3)
add(F,tick(),10.63,.5);add(F,whoosh(.7,150,3500),10.7,.6)
add(F,thud(),11.52,.8);add(F,thud(),11.83,.3)
add(F,whoosh(.35),11.95,.2);add(F,tick(1500),12.5,.6);add(F,thud(),12.5,.2);add(F,tick(),13.0,.4)
for i,m in enumerate((81,86,90)):add(F,bell(m,1),13.06+i*.07,.1)
add(F,whoosh(.5),13.5,.35);add(F,tick(),14.63,.5)
for i,m in enumerate((78,81,86)):add(F,bell(m,1),14.68+i*.07,.1)
for i,m in enumerate((74,78,81,86,90)):add(F,bell(m,1.4),15.1+i*.06,.075,(i-2)*.3)
add(F,whoosh(.75,150,4000),16.25,.55);add(F,whoosh(.7,2000,9000),17.0,.16);add(F,pop(),17.8,.25);add(F,pop(480,1000),18.0,.25)
# short room reverb on both
ir=filt(rng.standard_normal(int(.9*sr)),300,6000)*np.exp(-T(.9)*6);ir/=np.sqrt((ir**2).sum())
def rev(x):
    n=1<<21;return np.stack([np.fft.irfft(np.fft.rfft(x[:,c],n)*np.fft.rfft(np.roll(ir,c*37),n),n)[:N] for c in(0,1)],1)
Y=M+F;Y=Y+.13*rev(Y);Y=np.tanh(Y*1.25);t=np.arange(N)/sr;Y*=np.minimum(1,(20-t)/.35)[:,None];Y/=abs(Y).max()/.9
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((Y*32767).astype('<i2').tobytes());print(n,'clacks')
