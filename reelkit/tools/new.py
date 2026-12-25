"""start a new reel:  python3 tools/new.py NAME   -> /home/claude/work/NAME, a copy of the newest engine to rewrite scene by scene"""
import sys, os, shutil, re
R = '/home/claude/work'; n = sys.argv[1]; assert re.fullmatch(r'[a-z][a-z0-9_]*', n) and n not in ('v8', 'v9', 'starter', 'draw', 'rit', 'geo', 'tools', 'out', 'aud'), 'use a short lowercase name'
d = f'{R}/{n}'; os.makedirs(d, exist_ok=True)
for a, b in (('v9/core.py', 'core.py'), ('v9/vec9.py', 'vec9.py'), ('v9/prep9.py', 'prep.py'), ('v9/words9.py', 'words.py'), ('v9/night9.py', 'night.py'), ('v9/audview9.py', 'audview.py'), ('starter/fx.py', 'fx.py'), ('starter/eng.py', 'eng.py'), ('starter/synth.py', 'synth.py'), ('starter/score.py', 'score.py')):
    if os.path.exists(f'{d}/{b}'): print('kept', b); continue
    s = open(f'{R}/{a}').read().replace(R+'/v9', d).replace(R+'/REEL', d).replace("KEY = 'krampus'", f"KEY = '{n}'").replace("else 'krampus'", f"else '{n}'").replace('krampus_mix.wav', f'{n}_mix.wav'); s = s.replace('GAP = {2: .45, 7: .35, 10: 1.05}', 'GAP = {}               ') if b == 'core.py' else s; open(f'{d}/{b}', 'w').write(s)
if not os.path.exists(d+'/cams.json'): open(d+'/cams.json', 'w').write('{}'); print('ready:', d)
