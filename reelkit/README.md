# Reel kit
Everything used to make the drawn, narrated reels: voice, drawings, 3D camera, transitions, captions, music, export.

    git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/nehasulbhewar959-rgb/khushaal-videos.git ~/kv && cd ~/kv
    git sparse-checkout set --no-cone '/reelkit/' && git checkout -q main
    bash reelkit/setup.sh && cd /home/claude/work && python3 models.py

Then read GUIDE.md. Fonts are from Google Fonts (open licences), maps from Natural Earth (public domain).
