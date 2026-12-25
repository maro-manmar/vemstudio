import numpy as np
from scipy.io import wavfile
sr=44100;dur=552/30;n=int(sr*dur);t=np.arange(n)/sr;L=np.zeros(n);b=.6
f=lambda m:440*2**((m-69)/12)
ch=[[57,60,64,71],[53,57,60,67],[48,55,64,67],[55,59,62,69]]
def add(s,x):
    i=int(s*sr)
    if i>=n:return
    e=min(n,i+len(x));L[i:e]+=x[:e-i]
k=0;s=0
while s<dur:
    c=ch[k%4];tt=np.arange(int(sr*2.9))/sr;env=np.minimum(tt/.5,1)*np.minimum((2.9-tt)/.6,1).clip(0)
    add(s,sum(np.sin(2*np.pi*f(m)*tt)+.4*np.sin(2*np.pi*f(m)*1.003*tt) for m in c)*env*.035)
    tt=np.arange(int(sr*.9))/sr
    for j in range(8):add(s+j*b/2,(np.sin(2*np.pi*f(c[[0,2,1,3,2,1,3,2][j]]+12)*tt)+.3*np.sin(4*np.pi*f(c[[0,2,1,3,2,1,3,2][j]]+12)*tt))*np.exp(-5*tt)*.10)
    tt=np.arange(int(sr*.35))/sr
    for j in range(4):add(s+j*b,np.sin(2*np.pi*(50*tt+4*(1-np.exp(-30*tt))))*np.exp(-11*tt)*.26)
    tt=np.arange(int(sr*1.1))/sr
    add(s,np.sin(2*np.pi*f(c[0]-12)*tt)*np.exp(-2*tt)*.16);k+=1;s+=2.4
L*=np.minimum(t/.05,1)*np.clip((dur-t)/1.6,0,1);L/=abs(L).max()/.7
wavfile.write('music.wav',sr,(np.stack([L,np.roll(L,300)],1)*32767).astype(np.int16))
