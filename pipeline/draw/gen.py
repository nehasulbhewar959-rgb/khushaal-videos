import torch, sys, json, os
from diffusers import AutoPipelineForText2Image
torch.set_num_threads(2)
p = AutoPipelineForText2Image.from_pretrained('stabilityai/sd-turbo', torch_dtype=torch.bfloat16)
p.enable_attention_slicing(); p.vae.enable_tiling()
STY = ", detailed pen and ink line drawing, fine linework, cross hatching shading, anatomical illustration, black ink on plain white paper, centered, high detail"
J = {
 'ear': "human ear side view close-up, helix antihelix tragus earlobe",
 'fetus': "cute baby fetus curled up sleeping, peaceful closed eyes, detailed baby face, tiny hands and feet, umbilical cord",
 'womb': "baby fetus curled inside a round womb, sleeping, detailed face",
 'eye': "closed sleeping human eye with long eyelashes and eyebrow",
 'head': "human head side profile silhouette with detailed face, brain visible inside",
 'tree': "big old tree with many branches and deep roots underground",
 'door': "ornate arched wooden door slightly open with light",
 'mother': "pregnant woman side profile holding her belly, singing",
}
for k, pr in J.items():
    for s in range(4):
        f = f'{k}_{s}.png'
        if os.path.exists(f): continue
        img = p(pr + STY, num_inference_steps=2, guidance_scale=0.0, width=512, height=640, generator=torch.Generator().manual_seed(s*7+1)).images[0]
        img.save(f); print(f, flush=True)
