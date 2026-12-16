# Notes for Claude

Posting is automated by GitHub Actions (`.github/workflows/daily-reel.yml` → `daily.py`), not by Claude.
Owner setup is in SETUP.md. To add content, append tips to `tips.json` via `make_tips.py` (keep ids
sequential), run `python check_text.py`, and render a few with `render_tip.py` to check frames by eye.
Each tip uses one demo type from `slp/engine.py`: iris, shutter, iso, grid, lines, sky, histogram,
kelvin, focal, compare. Keep the look (dark, amber accent, logo header, logo outro) and the music
bed at about -14 LUFS. Never repost other people's photos.
