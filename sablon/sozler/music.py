import numpy as np, wave, sys
sr=44100; dur=float(sys.argv[2]); t=np.arange(int(sr*dur))/sr
def tone(f,a): return a*np.sin(2*np.pi*f*t)*(0.6+0.4*np.sin(2*np.pi*0.13*t+f))
pad=sum(tone(f,a) for f,a in [(110,.18),(164.81,.12),(220,.10),(277.18,.06),(329.63,.05)])
rng=np.random.default_rng(1); n=rng.standard_normal(len(t)); k=np.ones(400)/400
wind=np.convolve(n,k,'same')*0.6*(0.5+0.5*np.sin(2*np.pi*0.07*t))
x=pad+wind
for b in [1.2,5.6]:
  m=t>=b; tt=t[m]-b; x[m]+=0.25*np.exp(-tt*1.6)*(np.sin(2*np.pi*880*tt)+0.5*np.sin(2*np.pi*1320*tt))
env=np.minimum(1,t/1.5)*np.minimum(1,(dur-t)/1.5)
x=x*env; x=x/np.abs(x).max()*0.6
y=np.stack([x,x],1); y=(y*32767).astype(np.int16)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes()); w.close()
