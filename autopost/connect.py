#!/usr/bin/env python3
"""Connects a YouTube channel: shows a code, the owner types it at google.com/device and picks
any Google account, and the login is saved. Run by .github/workflows/connect.yml.

  python connect.py code NAME     get the code and show it
  python connect.py wait NAME     wait for the owner, then save the login
"""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import requests
import yaml

import autopost
import logins
from autopost import Problem

CODE_URL = "https://oauth2.googleapis.com/device/code"
SCOPE = "https://www.googleapis.com/auth/youtube"
GRANT = "urn:ietf:params:oauth:grant-type:device_code"
WAIT = {"authorization_pending", "slow_down"}
HELP = {
    "invalid_client": "Client ID या Client secret गलत है, या Client का type \"TVs and Limited Input devices\" नहीं है।",
    "access_denied": "Google पर Allow नहीं दबाया गया। दोबारा चलाएँ।",
    "expired_token": "Code का समय खत्म हो गया। दोबारा चलाएँ।",
}
TEMPLATE = """# {name} चैनल की settings. इसके वीडियो {name}/queue.json में हैं।

# schedule देखकर तसल्ली होने के बाद true करें।
enabled: false

# इस चैनल पर सिर्फ इसी folder और इसी सूची के वीडियो जाते हैं।
folder: {name}
queue: {name}/queue.json

timezone: Asia/Kolkata
times: ["13:00", "19:30"]
days_ahead: 2
category: 24                # 24 = Entertainment, 27 = Education, 28 = Science & Technology
language: hi
made_for_kids: false
"""


def clean(name):
    name = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    if not name or name in ("autopost", "maker", "videos"):
        raise Problem("चैनल का छोटा नाम English में लिखें, जैसे hacked")
    return name


def show(text):
    print(text, flush=True)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")


def keys():
    client = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    secret = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    if not (client and secret):
        raise Problem("GitHub secrets में GOOGLE_CLIENT_ID और GOOGLE_CLIENT_SECRET नहीं हैं।")
    return client, secret


def explain(response, doing):
    reason, message = autopost.reason_of(response)
    raise Problem(f"{doing}: {HELP.get(reason, message)} [{reason}]")


def get_code(name, code_file):
    client, _ = keys()
    r = requests.post(CODE_URL, data={"client_id": client, "scope": SCOPE}, timeout=60)
    if r.status_code != 200:
        explain(r, "Google")
    data = r.json()
    Path(code_file).write_text(json.dumps(data))
    minutes = int(data["expires_in"]) // 60
    show(
        f"# {name} जोड़ें\n\n"
        f"1. फ़ोन में यह खोलें: {data['verification_url']}\n"
        f"2. यह code डालें: **{data['user_code']}**\n"
        "3. चैनल वाला Google account और चैनल चुनें, फिर Allow दबाएँ।\n\n"
        f"Code {minutes} मिनट चलेगा।\n"
    )


def wait_for_login(code_file):
    client, secret = keys()
    data = json.loads(Path(code_file).read_text())
    pause = int(data.get("interval", 5))
    end = time.monotonic() + int(data["expires_in"])
    while time.monotonic() < end:
        time.sleep(pause)
        try:
            r = requests.post(
                autopost.TOKEN_URL,
                data={
                    "client_id": client,
                    "client_secret": secret,
                    "device_code": data["device_code"],
                    "grant_type": GRANT,
                },
                timeout=60,
            )
        except requests.RequestException:
            continue
        if r.status_code == 200:
            token = r.json()["refresh_token"]
            if os.environ.get("GITHUB_ACTIONS"):
                print(f"::add-mask::{token}", flush=True)
            return client, secret, token
        reason, _ = autopost.reason_of(r)
        if reason == "slow_down":
            pause += 5
        if reason not in WAIT and r.status_code < 500:
            explain(r, "Google")
    raise Problem(HELP["expired_token"])


def save_login(name, root, file, client, secret, token):
    channel_id, title, _ = autopost.YouTube(client, secret, token).channel()
    saved = logins.load(file)
    for other, login in saved.items():
        if other != name and login["channel_id"] == channel_id:
            raise Problem(f"{title} पहले से '{other}' नाम से जुड़ा है। कुछ नहीं बदला।")
    settings = Path(root) / "autopost" / "channels" / f"{name}.yml"
    wanted = None
    if settings.exists():
        wanted = (yaml.safe_load(settings.read_text(encoding="utf-8")) or {}).get("channel_id")
    wanted = wanted or saved.get(name, {}).get("channel_id")
    if wanted and wanted != channel_id:
        raise Problem(f"आपने {title} चुना, पर '{name}' दूसरे चैनल ({wanted}) का नाम है। कुछ नहीं बदला।")
    if not settings.exists():
        queue = Path(root) / name / "queue.json"
        queue.parent.mkdir(exist_ok=True)
        if not queue.exists():
            queue.write_text("[]\n")
        settings.write_text(TEMPLATE.format(name=name), encoding="utf-8")
    logins.add(file, name, channel_id, title, token, secret)
    show(f"# ✅ {title} जुड़ गया\n\nनाम: `{name}`, चैनल: https://www.youtube.com/channel/{channel_id}")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["code", "wait"])
    p.add_argument("name")
    p.add_argument("--root", default=autopost.HERE.parent)
    p.add_argument("--logins", default=autopost.HERE / "logins.json")
    p.add_argument("--code-file", required=True)
    args = p.parse_args(argv)
    try:
        name = clean(args.name)
        if args.step == "code":
            get_code(name, args.code_file)
        else:
            save_login(name, args.root, args.logins, *wait_for_login(args.code_file))
    except Problem as e:
        show(f"❌ {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
