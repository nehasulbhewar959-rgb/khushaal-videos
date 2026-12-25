import numpy as np, cv2
from scipy.io import wavfile
from scipy import signal
sr,x=wavfile.read('/home/claude/work/out/krampus_mix.wav'); x=x.astype(float)/32768; m=x.mean(1)
f,t,S=signal.spectrogram(m,sr,nperseg=4096,noverlap=2048); S=10*np.log10(S+1e-10); idx=np.geomspace(4,1500,300).astype(int); I=np.clip((S[idx]+95)/65,0,1)[::-1]; im=cv2.applyColorMap((cv2.resize(I,(1500,360))*255).astype(np.uint8),cv2.COLORMAP_INFERNO)
e=np.sqrt(np.maximum(0,signal.fftconvolve(m**2,np.ones(2400)/2400,'same')))[::len(m)//1500][:1500]; w=np.zeros((140,1500,3),np.uint8)
for i,v in enumerate(e): cv2.line(w,(i,139),(i,139-int(v*400)),(120,220,255),1)
cv2.imwrite('/tmp/aud.jpg',np.vstack([w,im]))
