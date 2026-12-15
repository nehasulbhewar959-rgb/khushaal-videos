import numpy as np, wave, subprocess
SR=44100; D=31.0; N=int(SR*D); t=np.arange(N)/SR
def env(n,a=.01,r=1.0):
    e=np.exp(-np.arange(n)/SR/r); k=int(a*SR); e[:k]*=np.linspace(0,1,k); return e
def note(f,dur,typ='piano'):
    n=int(dur*SR); tt=np.arange(n)/SR
    if typ=='piano': y=sum(np.sin(2*np.pi*f*h*tt)/h**1.6 for h in range(1,6))*env(n,.005,dur/3)
    if typ=='bell': y=(np.sin(2*np.pi*f*tt)+.5*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*4)+.3*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt*8))*env(n,.002,dur/2.5)
    if typ=='kal': y=(np.sin(2*np.pi*f*tt)+.35*np.sin(2*np.pi*f*3.1*tt)*np.exp(-tt*10))*env(n,.002,dur/4)
    return y
def add(buf,y,at,g):
    i=int(at*SR)
    if i>=N: return
    j=min(N,i+len(y)); buf[i:j]+=y[:j-i]*g
mus=np.zeros(N)
A=lambda m:440*2**((m-69)/12)
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
bar=4.0
for b in range(int(D/bar)+1):
    ch=chords[b%4]; n=int(bar*SR*1.25); tt=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*A(m-12)*tt+np.sin(2*np.pi*.3*tt)*.4)+.4*np.sin(2*np.pi*A(m)*1.003*tt) for m in ch)
    e=np.minimum(1,np.minimum(tt/1.2,(bar*1.25-tt)/1.2)); add(mus,pad*e*.06,b*bar,1)
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+24]
    for k in range(8):
        if b*bar+k*.5<1.0: continue
        add(mus,note(A(arp[k%4]),1.6,'piano'),b*bar+k*.5,.05)
# heartbeat pulse
for k in np.arange(1.0,D,1.0):
    for o,g in ((0,.25),(.22,.15)):
        n=int(.25*SR); tt=np.arange(n)/SR; add(mus,np.sin(2*np.pi*52*tt)*np.exp(-tt*22),k+o,g)
fade=np.ones(N); fo=int(1.5*SR); fade[-fo:]=np.linspace(1,0,fo); mus*=fade
# sfx
sfx=np.zeros(N)
bells=[.62,.88,1.82,2.56,3.66,5.0,6.18,7.98,8.94,10.04,11.26,12.02,13.28,14.64,15.56,16.7,17.76,18.52,19.9,20.7,22.52,23.84,25.1,25.86,27.02,28.3,29.8]
for i,b in enumerate(bells):
    typ='bell' if i%2==0 else 'kal'
    add(sfx,note(A([76,79,83,81,84][i%5]),1.8,typ),b,.18)
for b in [.62,6.18,15.56,18.4,22.76,29.8]:
    n=int(.6*SR); tt=np.arange(n)/SR; add(sfx,np.sin(2*np.pi*(55-20*tt)*tt)*np.exp(-tt*7),b,.5)
def w(name,y):
    y=np.clip(y,-1,1); a=(y*32767).astype(np.int16)
    with wave.open(name,'wb') as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(a.tobytes())
w('music.wav',mus/np.max(np.abs(mus))*.8); w('sfx.wav',sfx/np.max(np.abs(sfx))*.8)
