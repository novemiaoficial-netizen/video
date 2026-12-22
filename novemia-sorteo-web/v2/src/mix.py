import numpy as np,wave,subprocess
sr=48000;N=44*sr
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voz.mp3','-af','highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
m=np.frombuffer(wave.open('a.wav').readframes(N),'<i2').reshape(-1,2)/32768
V=np.zeros(N)
for a,b,t in((0,1.55,.3),(1.66,4.42,2.4),(4.45,6.90,5.5),(6.95,9.12,8.6),(9.36,10.2,12.0),(10.22,11.3,14.2),(11.36,12.68,16.2),(12.93,14.3,18.9),(14.34,17.08,20.4),(17.3,18.46,23.7),(18.48,20.87,25.0),(20.87,22.44,27.9),(22.46,23.76,29.6),(23.77,25.0,30.95),(25.03,25.88,32.7),(25.9,27.89,33.8),(27.9,28.72,36.0),(28.73,30.2,37.0),(30.22,31.4,39.2),(31.48,33.76,40.45)):
    s=v[int(a*sr):int(b*sr)].copy();k=int(.012*sr);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int(t*sr);V[i:i+len(s)]+=s
e=(np.add.reduceat(abs(V),np.arange(0,N,480))/480>.008).astype(float);g=np.zeros(len(e));x=0
for i in range(len(e)):
    j=e[i:i+8].max();x+=(j-x)*(.35 if j>x else .06);g[i]=x
d=1-.68*np.interp(np.arange(N),np.arange(len(g))*480,g)
V*=.8/abs(V).max();Y=m*d[:,None]*.62;act=abs(V)>.02
print('voz/musica dB',20*np.log10(V[act].std()/Y[act].std()))
Y=Y+V[:,None];Y/=max(1,abs(Y).max()/.97)
o=wave.open('mix.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((Y*32767).astype('<i2').tobytes())
