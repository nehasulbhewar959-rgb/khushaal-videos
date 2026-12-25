import torch, soundfile as sf, time, numpy as np, json, sys, os
import scipy.signal as ss
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2)
S=json.load(open('/home/claude/work/rit/scripts.json'))
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.bfloat16,low_cpu_mem_usage=True)
ref_text="Why is 3 unlucky? Here's where it actually began. One bad thing happens. Your brain starts counting. Then a second one. Now it's hunting for a third. The third arrives."
prompt=m.create_voice_clone_prompt(ref_audio="/home/claude/work/voice_ref.wav",ref_text=ref_text)
for key in sys.argv[1:]:
    d=f'/home/claude/work/rit/{key}'; os.makedirs(d,exist_ok=True); out=[]; lens=[]
    for i,ln in enumerate(S[key]['lines']):
        lf=f'{d}/l{i}.wav'
        if os.path.exists(lf):
            a,sr=sf.read(lf,dtype='float32')
        else:
            lim=int(12.5*(1.6+len(ln[1])/11.))          # stop runaway takes
            for tr in range(4):
                w,sr=m.generate_voice_clone(text=ln[1],language="English",voice_clone_prompt=prompt,do_sample=True,temperature=0.9 if tr<2 else .7,top_p=0.9,max_new_tokens=lim)
                if len(w[0])/sr < (lim-3)/12.5: break
                print('retry',key,i,flush=True)
            a=np.asarray(w[0],dtype=np.float32); nz=np.where(np.abs(a)>0.01)[0]
            a=a[max(0,nz[0]-240):nz[-1]+2400] if len(nz) else a
            sf.write(lf,a,sr)
        out+=[a,np.zeros(int(0.35*sr),np.float32)]; lens.append(len(a)/sr); print(key,i,round(len(a)/sr,2),flush=True)
    v=ss.resample_poly(np.concatenate(out),2,1)
    sf.write(f'{d}/vo.wav',(np.clip(v,-1,1)*32767).astype(np.int16),48000,subtype='PCM_16'); json.dump(lens,open(f'{d}/lens.json','w'))
print('ALLDONE',flush=True)
