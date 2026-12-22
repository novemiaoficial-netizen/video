import numpy as np,wave,subprocess
sr=48000;N=20*sr
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voz.mp3','-af','highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
m=np.frombuffer(wave.open('a.wav').readframes(N),'<i2').reshape(-1,2)/32768
V=np.zeros(N)
for a,b,t in((0,1.55,.25),(1.80,3.25,3.2),(3.36,6.84,6.05),(6.84,8.80,11.25),(8.85,9.70,13.9),(9.74,11.32,15.1),(11.36,13.95,17.1)):
    s=v[int(a*sr):int(b*sr)].copy();k=int(.012*sr);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int(t*sr);V[i:i+len(s)]+=s
e=(np.add.reduceat(abs(V),np.arange(0,N,480))/480>.008).astype(float);g=np.zeros(len(e));x=0
for i in range(len(e)):
    j=e[i:i+8].max();x+=(j-x)*(.35 if j>x else .06);g[i]=x
d=1-.68*np.interp(np.arange(N),np.arange(len(g))*480,g)
V*=.8/abs(V).max();Y=m*d[:,None]*.62;act=abs(V)>.02
print('voz/musica dB',20*np.log10(V[act].std()/Y[act].std()))
Y=Y+V[:,None];Y/=max(1,abs(Y).max()/.97)
o=wave.open('mix.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((Y*32767).astype('<i2').tobytes())
