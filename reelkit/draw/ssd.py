import torch, gc, os, time, sys
from diffusers import StableDiffusionXLPipeline, UNet2DConditionModel, LCMScheduler, AutoencoderKL
torch.set_num_threads(2); t0=time.time(); D=torch.bfloat16
M='segmind/SSD-1B'
STY=", 19th century wood engraving book illustration, masterful fine line etching, dramatic chiaroscuro lighting, deep blacks, glowing highlights, intricate detail, monochrome sepia ink"
NEG="text, letters, watermark, signature, frame, border, deformed, extra limbs, extra fingers, blurry, low quality, collage, split image"
J={
 'k_wall':"a long bare old stone wall of a snowy alpine village street at night, lit from the side by one hanging iron lantern, deep snow on the ground, wooden roofs with icicles above, empty street, falling snow",
 'k_face':"close portrait of Krampus, terrifying horned christmas devil of alpine folklore, two huge curved ram horns, shaggy black fur, goat ears, sharp fangs, burning eyes staring at the viewer, dark background, snowflakes",
 'k_beast':"full body Krampus, tall horned hairy goat demon standing in deep snow at night, huge curved horns, black shaggy fur, hooves, heavy iron chains hanging from his hands, big bells on his belt, dark pine forest behind, moonlight",
 'k_shoes':"a pair of old leather children's boots standing on a wooden floor beside a fireplace, filled with apples, nuts, candy and small wrapped gifts, one candle burning beside them, cozy old cottage at night",
 'k_bed':"a frightened little boy sitting up in an old wooden bed at night, holding his blanket up to his chin, wide eyes, large empty bare wall behind him, moonlight from a window, dark old bedroom",
 'k_basket':"Krampus the horned hairy demon seen from behind, walking away through a snowy pine forest at night, carrying a large empty woven wicker basket on his back, bundle of birch twigs in his hand, footprints in deep snow, moonlight",
 'k_parade':"procession of people wearing carved wooden horned demon masks and shaggy fur costumes walking through a snowy alpine village street at night, holding burning torches, smoke, old timber houses",
 'k_woods':"dark haunted pine forest at night, twisted bare trees, deep snow, thick fog between the trunks, narrow path disappearing into total darkness",
 'k_window':"an old wooden window seen from inside a dark room at night, one burning candle on the windowsill, frost on the glass, snowstorm and dark pine trees outside",
 'family2':"four people sitting close together around a small wooden table at night, an old bearded father in the middle and three young women with long braided hair beside him, all lit by one single candle, sad quiet faces, dark medieval stone cottage",
 'hearth2':"three christmas stockings hanging in a row from the wooden mantel above a big rustic stone fireplace with a blazing fire, front view, symmetrical, warm firelight, dark old cottage",
 'roof':"snow covered rooftops of an old village at night, one large brick chimney with smoke in the foreground, wide open starry sky above, glowing windows far below, falling snow",
 'nicholas':"portrait of Saint Nicholas, kind wise old man with long flowing white beard, hooded bishop robe with embroidery, candle light on his face, gentle eyes looking at the viewer, dark background",
 'cloak':"a lone hooded man in a long cloak seen from behind, walking through a narrow snowy medieval street at night carrying a glowing lantern, footprints in deep snow, old stone houses",
 'family':"a worried poor father sitting at a wooden table with his three grown daughters around him, one single candle lighting their faces, dark humble medieval cottage interior",
 'hearth':"large old stone fireplace with a roaring fire, three knitted stockings hanging from the wooden mantel, dark cottage room, warm glow on the floor",
 'tree':"magnificent tall christmas tree covered with glowing candles and ornaments, wrapped presents underneath, grand old living room at night, window with snow",
 'gift':"one wrapped gift box with a big ribbon bow lying on the snowy doorstep of an old wooden door at night, lantern hanging beside the door, footprints in the snow",
 'star':"one brilliant bright star with long rays in a vast starry night sky above a small snowy mountain village with a church, pine trees, glowing windows",
}
import json; F='/home/claude/work/draw/prompts.json'
if os.path.exists(F): J.update(json.load(open(F)))        # your own scene prompts: {"key": "what the picture shows"}
os.makedirs('/home/claude/work/draw/ss',exist_ok=True); os.chdir('/home/claude/work/draw/ss')
seeds=[int(x) for x in sys.argv[1].split(',')]; keys=sys.argv[2].split(',') if len(sys.argv)>2 else list(J)
if not all(os.path.exists(f'emb_{k}.pt') for k in keys):
    p=StableDiffusionXLPipeline.from_pretrained(M,unet=None,vae=None,torch_dtype=D,variant='fp16')
    for k in keys:
        with torch.no_grad(): e=p.encode_prompt(J[k]+STY,device='cpu',num_images_per_prompt=1,do_classifier_free_guidance=True,negative_prompt=NEG)
        torch.save([x for x in e],f'emb_{k}.pt')
    del p; gc.collect(); print('emb',time.time()-t0,flush=True)
unet=UNet2DConditionModel.from_pretrained(M,subfolder='unet',torch_dtype=D,variant='fp16')
vae=AutoencoderKL.from_pretrained('madebyollin/sdxl-vae-fp16-fix',torch_dtype=torch.float32); vae.enable_tiling()
p=StableDiffusionXLPipeline.from_pretrained(M,unet=unet,vae=None,text_encoder=None,text_encoder_2=None,torch_dtype=D)
p.scheduler=LCMScheduler.from_config(p.scheduler.config); p.load_lora_weights('latent-consistency/lcm-lora-ssd-1b'); p.fuse_lora(); p.set_progress_bar_config(disable=True)
print('loaded',time.time()-t0,flush=True)
import numpy as np; from PIL import Image
for s in seeds:
    for k in keys:
        f=f'{k}_{s}.png'
        if os.path.exists(f): continue
        t1=time.time(); e=torch.load(f'emb_{k}.pt')
        with torch.no_grad():
            z=p(prompt_embeds=e[0],negative_prompt_embeds=e[1],pooled_prompt_embeds=e[2],negative_pooled_prompt_embeds=e[3],num_inference_steps=6,guidance_scale=1.0,width=768,height=1344,generator=torch.Generator().manual_seed(100+s),output_type='latent').images
            im=vae.decode(z.float()/vae.config.scaling_factor).sample[0]
        a=((im.clamp(-1,1)+1)*127.5).byte().permute(1,2,0).numpy(); Image.fromarray(a).save(f); print(f,round(time.time()-t1,1),flush=True)
print('IMGDONE',flush=True)
