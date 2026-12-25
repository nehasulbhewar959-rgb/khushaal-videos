"""download the free models once per chat. usage: python3 models.py [voice] [draw] [depth] [words]   (no words = all)"""
import sys, time
from huggingface_hub import snapshot_download, hf_hub_download
M = dict(
    voice=[('Qwen/Qwen3-TTS-12Hz-1.7B-Base', None)],
    draw=[('segmind/SSD-1B', ['model_index.json', 'scheduler/*', 'tokenizer/*', 'tokenizer_2/*', 'text_encoder/config.json', 'text_encoder/model.fp16.safetensors', 'text_encoder_2/config.json', 'text_encoder_2/model.fp16.safetensors', 'unet/config.json', 'unet/diffusion_pytorch_model.fp16.safetensors', 'vae/config.json']),
          ('madebyollin/sdxl-vae-fp16-fix', ['config.json', 'diffusion_pytorch_model.safetensors']), ('latent-consistency/lcm-lora-ssd-1b', ['pytorch_lora_weights.safetensors'])],
    depth=[('depth-anything/Depth-Anything-V2-Small-hf', None), ('lllyasviel/Annotators', ['sk_model.pth', 'sk_model2.pth']), ('leonelhs/realesrgan', ['realesr-general-x4v3.pth'])],
    words=[('Systran/faster-whisper-base.en', None)])
for g in (sys.argv[1:] or list(M)):
    for repo, pat in M[g]:
        t = time.time()
        for tr in range(4):
            try: snapshot_download(repo, allow_patterns=pat); break
            except Exception as e:
                if tr == 3: raise
                print('retry', repo, str(e)[:120], flush=True); time.sleep(5)
        print(g, repo, round(time.time()-t), 's', flush=True)
print('MODELSDONE', flush=True)
