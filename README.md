# SLP Reels

Animated photography-tip Reels for Instagram **@shutterlensphotography**, rendered and posted
automatically every day by GitHub Actions. See **[SETUP.md](SETUP.md)** to switch it on.

- `tips.json` - the queue of tips (hook, animation, cheat sheet, caption). Posted in order.
- `slp/` - the video generator (logo, animations, original music with shutter clicks).
- `daily.py` - renders the next tip, publishes the video here, posts it to Instagram.
- `state/posted.json`, `POSTED.md` - what has been posted.
- `reels/` - every posted video.

Render one locally: `pip install pillow numpy` (plus ffmpeg), then `python render_tip.py 5 test.mp4`.
