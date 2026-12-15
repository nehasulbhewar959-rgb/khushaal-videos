import torch, soundfile as sf, time, numpy as np
from qwen_tts import Qwen3TTSModel
t=time.time()
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.bfloat16,low_cpu_mem_usage=True)
print('loaded',time.time()-t,flush=True)
ref_text=("Why is 3 unlucky? Here's where it actually began. One bad thing happens. Your brain starts counting. Then a second one. Now it's hunting for a third. The third arrives. And then it stops counting. The fourth and fifth? Your brain ignores them. Why 3? It's the smallest number that feels like a pattern. And the limit feels safe. Okay. It's over now. 3 isn't unlucky. It's how your mind ends a bad day. Comment 3 if you needed this. Send this to someone who needs a little luck.")
prompt=m.create_voice_clone_prompt(ref_audio="ref_full.wav",ref_text=ref_text)
lines=["Today is December 17th... and do you know the secret that keeps money growing?",
"Whatever you start today... expands!",
"So start saving some amount today... for yourself.",
"Keep saving that money, and check it every week.",
"Watch it grow... don't touch it!",
"By month end... you'll be shocked how much you kept!",
"Comment... what do you think about this idea? Will you do it?",
"If you want your money to multiply... start small today, and let time do the rest."]
pauses=[0.6,0.5,0.4,0.45,0.5,0.6,0.6,0]
out=[];sr=24000
for i,l in enumerate(lines):
    w,sr=m.generate_voice_clone(text=l,language="English",voice_clone_prompt=prompt,do_sample=True,temperature=0.95,top_p=0.9)
    a=w[0];sf.write(f'line{i}.wav',a,sr);out.append(a);out.append(np.zeros(int(pauses[i]*sr),dtype=a.dtype))
    print('line',i,round(len(a)/sr,2),round(time.time()-t),flush=True)
sf.write('vo_clone2.wav',np.concatenate(out),sr);print('done',time.time()-t,flush=True)
