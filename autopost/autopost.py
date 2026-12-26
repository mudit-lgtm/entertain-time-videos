#!/usr/bin/env python3
"""Personal YouTube auto-poster. Run daily by .github/workflows/autopost.yml.

Each run looks at the next few days, finds the posting times that are still empty, and
uploads the next videos of the queue as private with a publish time. YouTube itself makes
them public at that time, so a late or missed run does not make a post late.

Settings of a channel: autopost/channels/<channel>.yml. Its videos: its queue.json.

  python autopost.py validate   check the settings and queues, no internet needed
  python autopost.py plan       show what would be uploaded, upload nothing
  python autopost.py run        upload
"""

import argparse
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
import yaml

import logins

HERE = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/mudit-lgtm/entertain-time-videos/main"
TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos"
CHUNK = 8 * 1024 * 1024  # must be a multiple of 256 KiB
SLOT_GAP = timedelta(minutes=45)  # a video this close to a slot fills the slot
LEAD = timedelta(minutes=30)  # YouTube needs time to process a video before it goes public
RETRY_WAIT = 5

HELP = {
    "invalid_grant": "चैनल का login बंद हो गया है। Connect a channel से दोबारा जोड़ें।",
    "uploadLimitExceeded": "YouTube ने इस चैनल की आज की upload limit पूरी बताई है। कल अपने आप फिर कोशिश होगी।",
    "quotaExceeded": "आज का मुफ़्त API कोटा खत्म। कल अपने आप फिर कोशिश होगी।",
    "youtubeSignupRequired": "इस Google account पर कोई YouTube चैनल नहीं है। सही account से दोबारा जोड़ें।",
    "accessNotConfigured": "Google Cloud में YouTube Data API v3 चालू नहीं है (README स्टेप 1)।",
}


class Problem(Exception):
    """Something the owner has to know about. Stops this channel only."""


# ---------- channel files ----------


def load_channels(folder):
    files = sorted(p for p in Path(folder).glob("*.yml") if not p.name.startswith("_"))
    return [(p.stem, yaml.safe_load(p.read_text(encoding="utf-8")) or {}) for p in files]


def norm(title):
    return " ".join(unicodedata.normalize("NFC", title).casefold().split())


def slot_times(channel):
    out = []
    for t in channel.get("times", []):
        if not isinstance(t, str):  # YAML reads a bare 19:30 as the number 1170
            raise ValueError(f'time {t!r} needs quotes, like "19:30"')
        out.append(datetime.strptime(t, "%H:%M").time())
    return sorted(out)


def check_settings(name, channel):
    bad = []
    for key in ("folder", "queue", "timezone", "times"):
        if not channel.get(key):
            bad.append(f"{name}: '{key}' is missing")
    if bad:
        return bad
    if not re.fullmatch(r"[a-z0-9-]+", channel["folder"]):
        bad.append(f"{name}: folder must be a plain folder name")
    try:
        ZoneInfo(channel["timezone"])
        slot_times(channel)
    except Exception as e:
        bad.append(f"{name}: {e}")
    if not 1 <= int(channel.get("days_ahead", 2)) <= 14:
        bad.append(f"{name}: days_ahead must be 1 to 14")
    return bad


def check_apart(channels):
    """Two channels may never share a YouTube channel, a folder or a queue."""
    bad = []
    for n, (a, one) in enumerate(channels):
        for b, two in channels[n + 1 :]:
            for key in ("channel_id", "folder", "queue"):
                if one.get(key) and one.get(key) == two.get(key):
                    bad.append(f"{a} and {b} have the same {key}")
    return bad


def series_number(video):
    """12 for the file "12-some-name.mp4". Videos go up in this order."""
    digits = re.match(r"\d+", str(video.get("file") or ""))
    return int(digits[0]) if digits else None


def check_videos(name, channel):
    """Everything YouTube would refuse, found before anything is uploaded."""
    bad = []
    files, titles, numbers = set(), set(), set()
    for v in channel["videos"]:
        file, title = str(v.get("file") or ""), v.get("title") or ""
        description, tags = v.get("description") or "", v.get("tags") or []
        at = f"{name}/{file or '?'}"
        # a plain name, so a queue can only reach videos of its own folder
        if not re.fullmatch(r"[\w-][\w.-]*\.(mp4|mov|webm)", file):
            bad.append(f"{at}: file must be a video name in {channel['folder']}/, like 22-name.mp4")
        if not title:
            bad.append(f"{at}: title is missing")
        if len(title) > 100:
            bad.append(f"{at}: title has {len(title)} characters, the limit is 100")
        if len(description.encode()) > 5000:
            bad.append(f"{at}: description is over 5000 bytes")
        if any(c in title + description for c in "<>"):
            bad.append(f"{at}: YouTube does not allow < or > in title or description")
        # YouTube counts the commas, and quotes around a tag that has a space
        size = sum(len(t) + 1 + (2 if " " in t else 0) for t in tags)
        if size > 500:
            bad.append(f"{at}: tags are {size} characters, the limit is 500")
        number = series_number(v)
        if number is not None and number in numbers:
            bad.append(f"{at}: number {number} is used twice")
        if file in files:
            bad.append(f"{at}: file is used twice")
        if norm(title) in titles:
            bad.append(f"{at}: title is used twice")
        numbers.add(number)
        files.add(file)
        titles.add(norm(title))
    return bad


def with_videos(name, channel, root):
    """The channel with the videos of its queue.json, in series order."""
    queue = Path(root) / channel["queue"]
    if not queue.exists():
        raise Problem(f"{channel['queue']} नहीं मिली।")
    try:
        videos = json.loads(queue.read_text(encoding="utf-8"))
        if not isinstance(videos, list):
            raise ValueError("not a list")
        videos = [dict(v) for v in videos]
        last = float("inf")
        videos.sort(key=lambda v: last if series_number(v) is None else series_number(v))
        channel = {**channel, "videos": videos}
        bad = check_videos(name, channel)
    except (AttributeError, TypeError, ValueError):
        raise Problem(f"{channel['queue']} ठीक से नहीं लिखी गई है। README का नमूना देखें।") from None
    if bad:
        raise Problem("Queue में गलती है, कुछ upload नहीं किया:\n" + "\n".join(f"- {b}" for b in bad))
    return channel


# ---------- planning ----------


def parse_time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def free_slots(channel, taken, now):
    zone = ZoneInfo(channel["timezone"])
    today = now.astimezone(zone).date()
    slots = []
    for day in range(int(channel.get("days_ahead", 2)) + 1):
        for t in slot_times(channel):
            slot = datetime.combine(today + timedelta(days=day), t, zone)
            if slot < now + LEAD:
                continue
            if any(abs(slot - other) < SLOT_GAP for other in taken):
                continue
            slots.append(slot)
    return slots


def make_plan(channel, done, on_youtube, now):
    """Returns (pairs of slot and video, number of free slots, videos still waiting)."""
    taken = [parse_time(d["publish_at"]) for d in done.values() if d.get("publish_at")]
    taken += [v["time"] for v in on_youtube if v["time"]]
    titles = {norm(v["title"]) for v in on_youtube}
    waiting = [
        v
        for v in channel["videos"]
        if v.get("status", "waiting") == "waiting"  # anything else was sent already or is on hold
        and not v.get("video_id")
        and v["file"] not in done
        and norm(v["title"]) not in titles
    ]
    slots = free_slots(channel, taken, now)
    return list(zip(slots, waiting)), len(slots), len(waiting)


# ---------- YouTube ----------


def reason_of(response):
    try:
        error = response.json().get("error")
    except ValueError:
        return f"HTTP {response.status_code}", response.text[:300]
    if isinstance(error, str):  # the token address answers in this shape
        return error, response.json().get("error_description", "")
    errors = (error or {}).get("errors") or [{}]
    return errors[0].get("reason", f"HTTP {response.status_code}"), (error or {}).get("message", "")


def fail(response, doing):
    reason, message = reason_of(response)
    raise Problem(f"{doing}: {HELP.get(reason, message)} [{reason}]")


class YouTube:
    def __init__(self, client_id, client_secret, refresh_token):
        self.http = requests.Session()
        r = self.send(
            "POST",
            TOKEN_URL,
            data={
                "client_id": client_id,
                "client_secret": client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
        )
        if r.status_code != 200:
            fail(r, "Google login")
        self.http.headers["Authorization"] = f"Bearer {r.json()['access_token']}"

    def send(self, method, url, **kw):
        """Retries network errors and 5xx. Only for calls that are safe to repeat."""
        for attempt in range(4):
            try:
                r = self.http.request(method, url, timeout=60, **kw)
                if r.status_code < 500 or attempt == 3:
                    return r
            except requests.RequestException as e:
                if attempt == 3:
                    raise Problem(f"Internet error: {type(e).__name__}") from None
            time.sleep(RETRY_WAIT * 2**attempt)

    def get(self, what, **params):
        r = self.send("GET", f"{API}/{what}", params=params)
        if r.status_code != 200:
            fail(r, f"YouTube {what}")
        return r.json()

    def channel(self):
        items = self.get("channels", part="snippet,contentDetails", mine="true").get("items")
        if not items:
            raise Problem(HELP["youtubeSignupRequired"])
        c = items[0]
        return c["id"], c["snippet"]["title"], c["contentDetails"]["relatedPlaylists"]["uploads"]

    def uploads(self, playlist):
        """Every video of the channel with its title, state and public (or planned) time."""
        ids, page = [], {}
        while True:
            data = self.get(
                "playlistItems", part="contentDetails", playlistId=playlist, maxResults=50, **page
            )
            ids += [i["contentDetails"]["videoId"] for i in data.get("items", [])]
            if not data.get("nextPageToken"):
                break
            page = {"pageToken": data["nextPageToken"]}
        videos = []
        for n in range(0, len(ids), 50):
            data = self.get("videos", part="snippet,status", id=",".join(ids[n : n + 50]))
            for v in data.get("items", []):
                status = v["status"]
                when = status.get("publishAt")
                if not when and status.get("privacyStatus") == "public":
                    when = v["snippet"].get("publishedAt")
                videos.append(
                    {
                        "id": v["id"],
                        "title": v["snippet"]["title"],
                        "time": parse_time(when) if when else None,
                        "upload_status": status.get("uploadStatus"),
                        "rejection": status.get("rejectionReason"),
                    }
                )
        return videos

    def upload(self, path, body):
        size = path.stat().st_size
        r = self.send(
            "POST",
            UPLOAD,
            params={"uploadType": "resumable", "part": "snippet,status"},
            json=body,
            headers={"X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/*"},
        )
        if r.status_code != 200:
            fail(r, "Upload")
        session = r.headers["Location"]
        sent, tries, ask = 0, 0, False
        with path.open("rb") as f:
            while tries <= 5:
                if ask:  # after an error: ask how much arrived, don't send it all again
                    headers, data = {"Content-Range": f"bytes */{size}"}, b""
                else:
                    f.seek(sent)
                    data = f.read(CHUNK)
                    headers = {"Content-Range": f"bytes {sent}-{sent + len(data) - 1}/{size}"}
                try:
                    r = self.http.put(session, data=data, headers=headers, timeout=300)
                except requests.RequestException:
                    r = None
                if r is not None and r.status_code in (200, 201):
                    return r.json()["id"]
                if r is not None and r.status_code == 308:
                    got = r.headers.get("Range")
                    arrived = int(got.rsplit("-", 1)[1]) + 1 if got else 0
                    if arrived > sent:
                        tries = 0
                    elif not ask:
                        tries += 1
                    sent, ask = arrived, False
                elif r is not None and r.status_code < 500:
                    fail(r, "Upload")
                else:
                    tries, ask = tries + 1, True
                    time.sleep(RETRY_WAIT * 2 ** (tries - 1))
        raise Problem("Upload बीच में रुक गया। अगली बार अपने आप फिर कोशिश होगी।")

    def add_to_playlist(self, playlist, video_id):
        resource = {"kind": "youtube#video", "videoId": video_id}
        r = self.http.post(
            f"{API}/playlistItems",
            params={"part": "snippet"},
            json={"snippet": {"playlistId": playlist, "resourceId": resource}},
            timeout=60,
        )
        if r.status_code != 200:
            fail(r, "Playlist")


def fetch(folder, name, to):
    file = f"{RAW}/{folder}/{name}"
    target = Path(to) / "video"
    try:
        with requests.get(file, stream=True, timeout=120) as r:
            if r.status_code != 200:
                raise Problem(f"वीडियो नहीं मिला (HTTP {r.status_code}): {file}")
            with target.open("wb") as out:
                for part in r.iter_content(1024 * 1024):
                    out.write(part)
    except requests.RequestException as e:
        raise Problem(f"वीडियो download नहीं हुआ ({type(e).__name__}): {file}") from None
    if target.stat().st_size < 50_000:  # an error page or a Git LFS pointer, not a video
        raise Problem(f"यह वीडियो फ़ाइल नहीं लगती: {file}")
    return target


def video_body(channel, video, slot):
    language = channel.get("language", "hi")
    return {
        "snippet": {
            "title": video["title"],
            "description": video.get("description") or "",
            "tags": video.get("tags") or [],
            "categoryId": str(video.get("category_id") or channel.get("category", 24)),
            "defaultLanguage": language,
            "defaultAudioLanguage": language,
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": slot.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "selfDeclaredMadeForKids": bool(channel.get("made_for_kids", False)),
            "containsSyntheticMedia": bool(video.get("synthetic", False)),
        },
    }


# ---------- one channel ----------


def run_channel(name, channel, root, login, state, save, upload, now, say):
    client = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    secret = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    if not (login and client and secret):
        say("⏸️ अभी जुड़ा नहीं है। Actions में Connect a channel चलाएँ।")
        return
    token = logins.token_of(login, secret)
    if not token:
        raise Problem("Google client बदल गया है। Connect a channel से चैनल दोबारा जोड़ें।")
    yt = YouTube(client, secret, token)
    channel_id, title, playlist = yt.channel()
    say(f"चैनल: **{title}** (`{channel_id}`)")
    for wanted in (login["channel_id"], channel.get("channel_id")):
        if wanted and wanted != channel_id:
            raise Problem(f"यह दूसरा चैनल है। चाहिए था {wanted}। कुछ upload नहीं किया।")

    channel = with_videos(name, channel, root)
    on_youtube = yt.uploads(playlist)
    done = state.setdefault(name, {})
    ours = {d["video_id"] for d in done.values()}
    rejected = [v for v in on_youtube if v["id"] in ours and v["upload_status"] == "rejected"]
    if rejected:
        lines = ", ".join(f"{v['title']} ({v['rejection']})" for v in rejected)
        raise Problem(f"YouTube ने वीडियो रोका है, इसलिए posting रोक दी: {lines}")

    plan, slots, waiting = make_plan(channel, done, on_youtube, now)
    per_day = len(channel["times"])
    zone = ZoneInfo(channel["timezone"])
    for slot, video in plan:
        when = slot.astimezone(zone).strftime("%d %b, %I:%M %p")
        if not upload:
            say(f"- {when}: {video['title']}")
            continue
        with tempfile.TemporaryDirectory() as temp:
            path = fetch(channel["folder"], video["file"], temp)
            video_id = yt.upload(path, video_body(channel, video, slot))
        done[video["file"]] = {"video_id": video_id, "publish_at": slot.isoformat()}
        save()
        say(f"- ✅ {when}: [{video['title']}](https://youtu.be/{video_id})")
        if video.get("playlist"):
            try:
                yt.add_to_playlist(video["playlist"], video_id)
            except (Problem, requests.RequestException) as e:
                say(f"  ⚠️ playlist में नहीं जुड़ा: {e}")
    if not slots:
        say("अगले दिनों के सारे समय पहले से भरे हैं।")
    left = waiting - len(plan)
    say(f"Queue में बाकी: {left} वीडियो (करीब {left // per_day} दिन)।")
    if slots > len(plan):
        raise Problem("वीडियो खत्म हो गए! Queue में नए वीडियो जोड़ें।")


def main(argv=None, now=None):
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["validate", "plan", "run"])
    p.add_argument("--root", default=HERE.parent, help="folder of this repository")
    p.add_argument("--state", default=HERE / "state.json")
    p.add_argument("--logins", default=HERE / "logins.json")
    args = p.parse_args(argv)

    lines = []

    def say(text):
        print(text, flush=True)
        lines.append(text)

    channels = load_channels(Path(args.root) / "autopost" / "channels")
    bad = [b for name, c in channels for b in check_settings(name, c)] + check_apart(channels)
    if bad or not channels:
        print("\n".join(bad) or "No channel files found")
        return 1
    if args.mode == "validate":
        for name, c in channels:
            try:
                count = len(with_videos(name, c, args.root)["videos"])
                print(f"{name}: {count} videos, {len(c['times'])} a day. OK")
            except Problem as e:
                bad.append(name)
                print(f"{name}: {e}")
        return 1 if bad else 0

    state_file = Path(args.state)
    state = json.loads(state_file.read_text()) if state_file.exists() else {}

    def save():
        new = state_file.with_suffix(".tmp")
        new.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
        new.replace(state_file)

    saved = logins.load(args.logins)
    failed = False
    for name, channel in channels:
        say(f"\n## {name}\n")
        if not channel.get("enabled", False):
            say("⏸️ बंद है (enabled: false)। कुछ upload नहीं होगा।")
            if args.mode == "run":
                continue
        try:
            run_channel(
                name,
                channel,
                args.root,
                saved.get(name),
                state,
                save,
                args.mode == "run",
                now or datetime.now(timezone.utc),
                say,
            )
        except Problem as e:
            failed = True
            say(f"\n❌ {e}")
        except Exception as e:  # one broken channel must not stop the others
            failed = True
            say(f"\n❌ Unexpected {type(e).__name__}: {e}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
