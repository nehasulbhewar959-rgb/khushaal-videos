# /themeofluck reel pipeline (Dec 2026)
Copy this folder to /home/claude/work (paths are hardcoded), then:
- fonts: Poppins (system) ; pip install cairocffi qwen-tts faster-whisper --break-system-packages
- Hz reel: python3 hz2.py <vid>  (cfg.py lists freqs; vo/<vid>.wav = his old voice line "Listen to this N Hz frequency"; audio = tone only)
- Ritual reel: add script to rit/scripts.json -> python3 rit/gen.py <key> (Qwen3-TTS clone of voice_ref.wav, ~1 min/line, per-line cache) -> python3 ritual.py <key>
- Style: eng.py = constellation stars (11/11, 12/12), flash + shake on hook (SHAKE_X/Y measured from 11/22 reel), no IG logo / @handle.
