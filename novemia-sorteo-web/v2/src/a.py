import numpy as np,json,wave
sr=48000;N=44*sr;rng=np.random.default_rng(3)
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

B=.6 # 100 bpm
ch=[(50,(62,66,69,76)),(47,(59,62,66,73)),(43,(59,62,66,71)),(45,(61,64,69,74))]
mel=[0,2,1,3,2,1,3,2]
def soft(m,d=1.1):t=T(d);w=f(m);return (np.sin(2*np.pi*w*t)+.3*np.sin(4*np.pi*w*t)*np.exp(-t*5)+.12*np.sin(6*np.pi*w*t)*np.exp(-t*9))*np.exp(-t*4.2)*np.minimum(1,t/.004)
t=0;b=0
while t<42.4:
    root,c=ch[(b//4)%4]
    if b%4==0:add(M,pad(c,2.5),t,.03);add(M,bass(root-12,1.1),t,.2)
    full=5.4<=t<32.2 or t>=38.9
    if full:
        add(M,kick(),t,.26 if b%2==0 else .14)
        if b%2:add(M,nz(.12,1800,7000,38),t,.1,.1)
        add(M,shk(),t+.3,.07,.4)
        if b%4==2:add(M,bass(root-12,.5),t+.3,.15)
    for k in range(2):
        n=c[mel[(b*2+k)%8]]+(12 if full else 0);p=-.35 if k else .35
        add(M,soft(n),t+k*.3,.1,p);add(M,soft(n),t+k*.3+.45,.03,-p*2)
    t+=B;b+=1
for i,m in enumerate((38,50,62,66,69,74)):add(M,soft(m,1.6)if i else bass(38,1.4),42.4+i*.03,.13)
def clack(p,g=1):t=T(.09);w=1300*p;return g*(np.sin(2*np.pi*w*t)*np.exp(-t*75)+.4*np.sin(2*np.pi*w*2.31*t)*np.exp(-t*110)+.25*nz(.09,1500,8000,140))
def tick(w=2000):t=T(.04);return np.sin(2*np.pi*w*t)*np.exp(-t*160)+.4*nz(.04,2000,9000,180)
def pop(a=380,b=640):t=T(.12);return np.sin(2*np.pi*(a*t+(b-a)*t*t/.24))*np.exp(-t*24)*np.minimum(1,t/.003)
for i in range(5):
    t0=i*.11-1.05+.85*.5
    for k,g in((0,.3),(.27,.14)):
        if t0+k>0:add(F,clack(1+i*.05),t0+k,g,(i-2)*.35)
    add(F,tick(1500+90*i),2.95+i*.13,.12,(i-2)*.35)
W=lambda t,g=.2,d=.7:add(F,whoosh(d,250,3500),t,g)
W(5.0,.28);W(8.2);[W(x-.35,.16,.6) for x in(11.75,13.95,16.0)];W(18.3,.24);W(23.0,.22);W(27.5,.18);W(29.35,.18);W(32.25,.3);W(35.65,.2);W(38.6,.3)
for x in(20.7,21.45,21.95,24.95,28.8):add(F,pop(),x,.13)
for i in range(18):add(F,tick(1300),22.0+i*.035,.035)
for i in range(12):add(F,tick(1300),26.2+i*.04,.035)
for x in(28.7,34.95,35.35,36.6):add(F,tick(),x,.28)
for x in(30.1,30.75,31.35):add(F,pop(420,700),x,.13)
add(F,clack(.45,1.3),34.15,.4);add(F,clack(.45),34.42,.18)
for i,m in enumerate((74,81,86)):add(F,bell(m,1.4),37.05+i*.07,.05)
for x in(41.2,41.35):add(F,pop(),x,.13)
# short room reverb on both
ir=filt(rng.standard_normal(int(.9*sr)),300,6000)*np.exp(-T(.9)*6);ir/=np.sqrt((ir**2).sum())
def rev(x):
    n=1<<22;return np.stack([np.fft.irfft(np.fft.rfft(x[:,c],n)*np.fft.rfft(np.roll(ir,c*37),n),n)[:N] for c in(0,1)],1)
Y=M+F;Y=Y+.13*rev(Y);Y=np.tanh(Y*1.25);t=np.arange(N)/sr;Y*=np.minimum(1,(44-t)/.8)[:,None];Y/=abs(Y).max()/.9
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((Y*32767).astype('<i2').tobytes())
