# Setup: fully automatic daily Reels (free)

GitHub Actions renders the next tip from `tips.json` every day at **7:17 PM IST** and posts it to
Instagram **@shutterlensphotography**. No Claude or connectors needed. You only do this setup once.

## 1. Get an Instagram access token (about 10 minutes, free)
Your Instagram must be a **Professional account (Creator or Business)**.

1. Go to **https://developers.facebook.com** and log in with Facebook. Tap **Get started** if asked
   and register as a developer (free).
2. **My Apps → Create app**. Give it any name (e.g. `SLP Poster`).
   For the use case, choose **"Manage messaging & content on Instagram"**. Finish creating the app.
3. In the app's left menu open **Instagram → API setup with Instagram login**.
4. Under **"Generate access tokens"**, tap **Add account** and log in as **@shutterlensphotography**.
   Allow all permissions it asks for.
5. Next to the account, tap **Generate token** and copy the long token. Keep it secret: don't paste it
   in any chat.

## 2. Save the token in GitHub
1. Open **https://github.com/Sohansjain/slp-reels/settings/secrets/actions**
2. **New repository secret** → Name: `IG_ACCESS_TOKEN` → Secret: paste the token → **Add secret**.

## 3. (Recommended) Let it renew the token by itself
Instagram tokens expire after 60 days. The weekly "Refresh Instagram token" workflow renews it, and
it can save the new one if you give it permission:
1. Open **https://github.com/settings/personal-access-tokens/new**
2. Name: `slp token refresh`, Expiration: the longest offered (or no expiration).
3. Repository access: **Only select repositories → Sohansjain/slp-reels**.
4. Permissions → Repository permissions → **Secrets: Read and write**. Generate and copy it.
5. Save it as a second secret (same page as step 2): Name `GH_PAT`.

Without this, paste a fresh token (step 1.5 → step 2) about every 50 days.

## 4. Test it
**https://github.com/Sohansjain/slp-reels/actions** → **Daily Reel** → **Run workflow** → Run.
After about 3–5 minutes a new Reel appears on Instagram and in `POSTED.md`.
If it fails, open the run to read the error; GitHub also emails you when a run fails.

## Changing things
- **Topics:** edit `tips.json` (one entry per Reel). Run `python check_text.py` to check text fits.
- **Time:** edit the `cron` line in `.github/workflows/daily-reel.yml` (it is in UTC; 13:47 = 7:17 PM IST).
- **Pause:** Actions → Daily Reel → ⋯ → Disable workflow.
- Keep the repository **public**: Instagram downloads each video from it.
