# Shutter Lens Photography: daily Reel runbook

This repository makes and posts one animated photography-tip Reel a day to Instagram
@shutterlensphotography (account id `17841421545801490`) through the Windsor.ai connector.

## Daily run
1. Pick the first unchecked topic in `TOPICS.md`. If all are done, add 10 new beginner-friendly tips first.
2. Write `tips/tNN_<slug>.py` in the same style as `tips/t01_aperture.py`, using `slp/lib.py`:
   - 1080x1920, 12–20 seconds. Hook question in the first 2.5 s, then animated explanation, a short
     cheat sheet, then `outro()`.
   - Keep the look: dark background, amber accent, Inter font. `canvas()` draws the official logo
     (`logo.png`) and the "PHOTO TIP #NN" header; `outro(im, d, t, start)` shows the large logo. Keep
     content below y≈260 so it never overlaps the header.
   - Audio: `render(frame, DUR, out, style=NN % 4, clicks=(...scene-change times...))` adds an original
     music bed (beat, chords, arpeggio) plus a camera-shutter click at each scene change, mixed to
     -14 LUFS. Vary `style` (0–3) and optionally `bpm` (88–110) between Reels. Never leave a Reel silent;
     check with `ffmpeg -i FILE -af ebur128 -vn -f null -` that integrated loudness is about -14 LUFS.
3. Render to `reels/NN_<slug>.mp4`. Check 4–5 frames by eye (ffmpeg -ss … -frames:v 1) for cut-off or
   overlapping text before posting.
4. Commit and push to `main`. Use a URL pinned to the commit (the `main` URL can serve a stale cached file):
   `https://raw.githubusercontent.com/Sohansjain/slp-reels/<full commit sha>/reels/NN_<slug>.mp4`
   Confirm with `curl -sI` that it returns HTTP 200 and its content-length equals the local file size. If it does not (for example the repository is
   private), stop and report it; don't post.
5. Post with Windsor `instagram_create_video_post` (account above), `share_to_feed: true`.
   Caption: a one-line hook, 2–4 short lines with the key takeaway, a "Save this" / "Follow" call to
   action, then 5 specific hashtags (e.g. #photographytips #aperture #indianphotography #camerasettings
   #learnphotography). Never claim the content is someone else's work.
6. Tick the topic in `TOPICS.md`, add a row to `POSTED.md` with the returned media id, commit and push.
7. Read comments on the last 7 days of posts (Windsor `get_data`, comment fields). Reply briefly and
   kindly to genuine questions. Do not reply to spam, do not delete or hide anything, and do not send DMs.

## Weekly (Sundays)
Pull 7-day reach, views, saves, shares and follows for the Reels in `POSTED.md` and append a short
summary to `REPORT.md`: which topics did best, and adjust the order of upcoming topics toward them.

## Notes
- Windsor.ai cannot delete Instagram posts (no permission). If a post must go, the owner deletes it in the app.

## Never
- Repost other people's photos or videos.
- Delete posts, change the profile/bio, follow/unfollow, or spend money.
- Buy or use engagement services.
