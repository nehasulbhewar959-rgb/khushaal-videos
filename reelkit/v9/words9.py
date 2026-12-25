import json, difflib, re
from faster_whisper import WhisperModel
import soundfile as sf, numpy as np
from scipy.signal import resample_poly
def load(f): a,sr=sf.read(f,dtype='float32'); return resample_poly(a,16000,sr).astype(np.float32) if sr!=16000 else a
import sys; K=sys.argv[1] if len(sys.argv)>1 else 'krampus'; B=f'/home/claude/work/rit/{K}'; LN=json.load(open('/home/claude/work/rit/scripts.json'))[K]['lines']; lens=json.load(open(B+'/lens.json'))
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2); n=lambda w:re.sub(r'[^a-z0-9]','',w.lower()); out=[]
for i,l in enumerate(LN):
    seg,_=m.transcribe(load(f'{B}/l{i}.wav'),word_timestamps=True,beam_size=5,condition_on_previous_text=False,hallucination_silence_threshold=.6,no_repeat_ngram_size=3); hw=[w for s in seg for w in s.words]; print(i,round(lens[i],2),' '.join(w.word.strip() for w in hw))
    sw=l[0].split(); t=[None]*len(sw); sm=difflib.SequenceMatcher(None,[n(w) for w in sw],[n(w.word) for w in hw],autojunk=False)
    for a,b,k in sm.get_matching_blocks():
        for q in range(k): t[a+q]=(hw[b+q].start,hw[b+q].end)
    d=lens[i]; j=0
    while j<len(sw):                       # spread unmatched words over their gap
        if t[j] is None:
            e=j
            while e<len(sw) and t[e] is None: e+=1
            a=t[j-1][1] if j else 0.; b=t[e][0] if e<len(sw) else d; L=[len(w)+1 for w in sw[j:e]]; c=a
            for q in range(j,e): s=(b-a)*L[q-j]/sum(L); t[q]=(c,c+s); c+=s
            j=e
        else: j+=1
    for q in range(1,len(t)): t[q]=(max(t[q][0],t[q-1][0]+.05),max(t[q][1],t[q][0]+.05))
    out.append([[w,round(a,3),round(b,3)] for w,(a,b) in zip(sw,t)])
json.dump(out,open(B+'/words.json','w'))
