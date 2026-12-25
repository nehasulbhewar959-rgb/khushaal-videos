# Reel kit: how every tool works
Run everything from /home/claude/work after `setup.sh`. NAME = short lowercase name of the reel.

## Files
| file | what it does |
|---|---|
| rit/scripts.json | the scripts: `"NAME": {"title": ["SMALL LINE", "Big word"], "sign": "closing words", "lines": [[caption, spoken, [highlighted words], "", "", scene], ...]}`; the last scene is `cta` |
| rit/gen.py NAME | his cloned voice (Qwen3-TTS, reference voice_ref.wav); one wav per line, finished lines are skipped, so delete rit/NAME/lN.wav to redo a line |
| NAME/words.py | exact time of every spoken word (prints what it heard: compare with the script) |
| draw/ssd.py SEEDS KEYS | engraving-style drawings, 768x1344. Put `{"NAME_scene": "what the picture shows"}` in draw/prompts.json. Output draw/ss/KEY_SEED.png |
| NAME/prep.py k_SCENE:draw/ss/KEY_SEED.png[:gamma[:flip]] | drawing -> sharp tone, ink lines, stroke order, depth, relief. Scene `owl` needs `k_owl` |
| NAME/night.py | turns a daylight background into night |
| tools/new.py NAME | makes the folder NAME with a working engine |
| NAME/eng.py | scenes. `times`, `sheet 0.5,2,4 out.jpg .3 6`, `render 0 0 out.mp4` |
| NAME/fx.py | lettering, icons, pills, 10 transitions, 8 caption animations, focus pulls, film look |
| NAME/core.py | 2.5D camera and light (`drawill`), snow, dust, twinkle, glows, bloom, flame, wave (moving fire), palettes |
| NAME/vec9.py, v8/vec.py | vector figures: Santa, Krampus, reindeer and sled, bells, chain, eyes, claws, parchment, gifts, coins, stocking, moon, world map (geo/) |
| NAME/score.py + synth.py | music and sound cues made from scratch, voice mix |
| tools/render.sh NAME "Title" | both halves in parallel + sound at -14 LUFS -> out/Title.mp4 |
| tools/finish.sh | only join, sound and encode |
| tools/check.py VIDEO SHEET.jpg | 2 frames a second + what the voice is heard to say over the music |
| v8/, v9/ | complete source of "Santa Secret" and "Krampus Dark Santa": copy ideas, never whole scenes |

## The camera: `im, depth, cam = drawill(k_name, palette, t, keys, light, ...)`
- keys `[(time, x, y, zoom), ...]`, x and y 0..1 on the page. Zoom 1.1 whole page, 2+ a detail. Fast moves get motion blur by themselves.
- light `(x, y)` or a function of time. `amb` base light, `kd` lamp strength, `fog` distance haze.
- `lp` 0..1.25 draws the lines one by one, `pp` 0..1.05 floods in the colour.
- `dk` depth strength (1.5-2 strong), `orb=lambda t: (px, py)` sways the camera round the scene: this is the 3D effect.
- `toscreen(cam, x, y)` = where a point of the page is on screen, to pin eyes, fire or labels on a drawing.
- `over(im, layer, depth, thr)` hides a layer behind things nearer than thr: figures can stand behind a house.
- cams.json in the reel folder holds numbers: `k_NAME_light`, `k_NAME_glows` [[x, y, radius]], `focus` {"scene": [[t, depth, blur]]}.
- Own colours: `PAL['x'] = pal([(0,(r,g,b)), ... (1,(r,g,b))])`, with the same key in `BG` and `FOGC` (these two are BGR).

## Own scenes
`def sc_owl(t, D): ... return image, depth` then `fx.SC['owl'] = sc_owl`. `said('word')` gives the time a word is spoken; lock each event to it (subtract `T0('owl')`).
Best scenes mix the drawing with something moving that tells the line: eyes opening, a door creaking, a map, a counter, a list being written.
`fx.TR['owl'] = 'burn'` picks the cut into a scene. Kinds: claws smoke wick blackout drag shutters burn fog blink drip. Write a new one now and then.

## Limits of the machine (2 cores, 8 GB, no GPU)
Drawings (4.3 GB) must not run together with the voice or prep: the system kills one. One after the other.
Times: drawing 145 s, voice 30 s a line, prep 60-75 s a drawing, full render of a 55 s reel 7-8 min.
Run anything over 10 minutes in the background with a log and wait for its last word (ALLDONE, IMGDONE, MODELSDONE).
