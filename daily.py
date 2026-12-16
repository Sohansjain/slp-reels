"""Daily job run by GitHub Actions: render the next tip, publish its video in this repo, post it to Instagram.

Needs the secret IG_ACCESS_TOKEN (Instagram API with Instagram Login). DRY_RUN=1 renders only.
"""
import json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path.insert(0, ROOT)
REPO = os.environ.get("GITHUB_REPOSITORY", "Sohansjain/slp-reels")
API = "https://graph.instagram.com/v22.0"
USERNAME = "shutterlensphotography"
DRY = os.environ.get("DRY_RUN") == "1"
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "").strip()


def sh(*a): return subprocess.run(a, check=True, capture_output=True, text=True).stdout.strip()


def api(method, path, **params):
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}" + ("?" + data.decode() if method == "GET" else "")
    req = urllib.request.Request(url, data=None if method == "GET" else data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        if TOKEN: body = body.replace(TOKEN, "***")
        sys.exit(f"Instagram API error {e.code} on {path}: {body}")


def commit_push(msg, *paths):
    sh("git", "add", *paths)
    if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode == 0: return
    sh("git", "commit", "-m", msg)
    for i in range(4):
        if subprocess.run(["git", "push", "origin", "HEAD:main"]).returncode == 0: return
        time.sleep(5 * (i + 1)); subprocess.run(["git", "pull", "--rebase", "origin", "main"])
    sys.exit("git push failed")


def main():
    if not DRY and not TOKEN:
        sys.exit("IG_ACCESS_TOKEN secret is missing. See SETUP.md, step 2.")
    tips = json.load(open("tips.json")); posted = json.load(open("state/posted.json"))
    done = {p["id"] for p in posted}
    todo = [t for t in tips if t["id"] not in done]
    if not todo: sys.exit("All tips in tips.json are posted. Add more tips to tips.json.")
    tip = todo[0]; tid = tip["id"]
    slug = tip["title"].lower().replace(" ", "_").replace("/", "").replace("+", "plus").replace("-", "minus")
    video = f"reels/{tid:02d}_{slug}.mp4"
    print(f"Tip {tid}: {tip['title']} -> {video}")

    from slp.engine import render_tip
    render_tip(tip, video)
    loud = subprocess.run(["ffmpeg", "-i", video, "-af", "ebur128", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    i_lufs = float(loud.rsplit("I:", 1)[1].split("LUFS")[0])
    print(f"Loudness {i_lufs} LUFS")
    if i_lufs < -20: sys.exit("Video is too quiet; not posting.")
    if DRY: print("DRY_RUN: rendered only."); return

    if api("GET", "me", fields="user_id,username").get("username") != USERNAME:
        sys.exit(f"The token is not for @{USERNAME}; not posting.")
    me = api("GET", "me", fields="user_id")["user_id"]

    commit_push(f"Add Reel {tid:02d}: {tip['title']}", video)
    sha = sh("git", "rev-parse", "HEAD")
    url = f"https://raw.githubusercontent.com/{REPO}/{sha}/{video}"
    size = os.path.getsize(video)
    for _ in range(24):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
                if int(r.headers.get("Content-Length", 0)) == size: break
        except urllib.error.URLError: pass
        time.sleep(5)
    else: sys.exit(f"Video URL not reachable: {url} (is the repository public?)")

    c = api("POST", f"{me}/media", media_type="REELS", video_url=url, caption=tip["caption"],
            share_to_feed="true", thumb_offset="9000")["id"]
    for _ in range(60):
        st = api("GET", c, fields="status_code,status")
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") in ("ERROR", "EXPIRED"): sys.exit(f"Instagram could not process the video: {st}")
        time.sleep(10)
    else: sys.exit("Instagram took too long to process the video.")
    media = api("POST", f"{me}/media_publish", creation_id=c)["id"]
    link = api("GET", media, fields="permalink").get("permalink", "")
    print(f"Posted media {media} {link}")

    ist = datetime.now(timezone(timedelta(hours=5, minutes=30))).date().isoformat()
    posted.append(dict(id=tid, date=ist, video=video, media_id=media, permalink=link))
    json.dump(posted, open("state/posted.json", "w"), indent=1)
    with open("POSTED.md", "a") as f:
        f.write(f"| {tid:02d} | {ist} | {tip['title']} | {video} @ {sha[:7]} | {media} |\n")
    commit_push(f"Log Reel {tid:02d} as posted", "state/posted.json", "POSTED.md")


if __name__ == "__main__":
    main()
