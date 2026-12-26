"""python -m pytest autopost     A small fake YouTube runs on this computer; nothing real is touched."""

import copy
import json
import os
import re
import subprocess
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import pytest
import yaml

import autopost
import connect
import logins

NOW = datetime(2026, 12, 27, 2, 37, tzinfo=timezone.utc)  # 08:07 in India


class Fake:
    """What the fake YouTube holds, and what it was told to do wrong."""

    def __init__(self):
        self.videos, self.playlist, self.sessions = [], [], {}
        self.pending, self.channel_id = 2, "UC1"
        self.login_ok, self.break_puts, self.refuse_upload = True, 0, None

    def add(self, title, status):
        vid = f"vid{len(self.videos)}"
        published = status.pop("published", "2020-01-01T00:00:00Z")
        self.videos.append(
            {"id": vid, "snippet": {"title": title, "publishedAt": published}, "status": status}
        )
        return vid


@pytest.fixture
def yt(monkeypatch):
    fake = Fake()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def reply(self, code, body=None, headers=()):
            data = json.dumps(body or {}).encode()
            self.send_response(code)
            for k, v in headers:
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def read(self):
            return self.rfile.read(int(self.headers.get("Content-Length") or 0))

        def do_GET(self):
            url = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            if url.path == "/video.mp4":
                data = b"v" * 700_000
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            elif url.path == "/channels":
                item = {
                    "id": fake.channel_id,
                    "snippet": {"title": "Test"},
                    "contentDetails": {"relatedPlaylists": {"uploads": "UU1"}},
                }
                self.reply(200, {"items": [item]})
            elif url.path == "/playlistItems":  # newest first, 50 on a page
                start = int(q.get("pageToken", 0))
                page = fake.videos[::-1][start : start + 50]
                body = {"items": [{"contentDetails": {"videoId": v["id"]}} for v in page]}
                if start + 50 < len(fake.videos):
                    body["nextPageToken"] = str(start + 50)
                self.reply(200, body)
            elif url.path == "/videos":
                ids = q["id"].split(",")
                assert len(ids) <= 50
                self.reply(200, {"items": [v for v in fake.videos if v["id"] in ids]})

        def do_POST(self):
            url, body = urlparse(self.path), self.read()
            if url.path == "/token":
                if b"device_code" in body and fake.pending:
                    fake.pending -= 1
                    self.reply(428, {"error": "authorization_pending"})
                elif b"device_code" in body and fake.login_ok:
                    self.reply(200, {"access_token": "good", "refresh_token": "secret-refresh"})
                elif fake.login_ok:
                    self.reply(200, {"access_token": "good"})
                else:
                    self.reply(400, {"error": "invalid_grant", "error_description": "expired"})
                return
            if url.path == "/device":
                code = {"device_code": "dev", "user_code": "ABC-DEF", "expires_in": 60}
                self.reply(200, {**code, "interval": 0, "verification_url": "https://google.com/device"})
                return
            assert self.headers["Authorization"] == "Bearer good"
            if url.path == "/playlistItems":
                fake.playlist.append(json.loads(body)["snippet"]["resourceId"]["videoId"])
                self.reply(200)
            elif fake.refuse_upload:
                error = {"errors": [{"reason": fake.refuse_upload}], "message": "no"}
                self.reply(400, {"error": error})
            else:
                key = f"s{len(fake.sessions)}"
                size = int(self.headers["X-Upload-Content-Length"])
                fake.sessions[key] = {"meta": json.loads(body), "got": b"", "size": size}
                self.reply(200, headers=[("Location", f"{base}/put/{key}")])

        def do_PUT(self):
            s, data = fake.sessions[self.path.rsplit("/", 1)[1]], self.read()
            m = re.match(r"bytes (\d+)-", self.headers["Content-Range"])
            if m:
                assert int(m[1]) == len(s["got"])
                if fake.break_puts:  # half of the piece arrives, then an error
                    fake.break_puts -= 1
                    s["got"] += data[: len(data) // 2]
                    self.reply(503)
                    return
                s["got"] += data
            if len(s["got"]) == s["size"]:
                vid = fake.add(s["meta"]["snippet"]["title"], dict(s["meta"]["status"]))
                self.reply(200, {"id": vid})
            else:
                arrived = [("Range", f"bytes=0-{len(s['got']) - 1}")] if s["got"] else []
                self.reply(308, headers=arrived)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    base = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
    fake.base = base
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.setattr(autopost, "TOKEN_URL", f"{base}/token")
    monkeypatch.setattr(autopost, "API", base)
    monkeypatch.setattr(connect, "CODE_URL", f"{base}/device")
    monkeypatch.setattr(autopost, "UPLOAD", f"{base}/upload")
    monkeypatch.setattr(autopost, "RETRY_WAIT", 0)
    monkeypatch.setattr(autopost, "CHUNK", 256 * 1024)
    for name in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"):
        monkeypatch.setenv(name, "x")
    yield fake
    server.shutdown()


CHANNEL = {
    "enabled": True,
    "folder": "one",
    "queue": "one/queue.json",
    "timezone": "Asia/Kolkata",
    "times": ["13:00", "19:30"],
    "days_ahead": 1,
    "videos": [
        {"file": f"v{n}.mp4", "title": f"Video {n}", "playlist": "PL1"} for n in range(8)
    ],
}


def other(name, **changes):
    """A second channel with its own folder."""
    return {**CHANNEL, "folder": name, "queue": f"{name}/queue.json", **changes}


@pytest.fixture
def go(yt, tmp_path, monkeypatch, capsys):
    settings = tmp_path / "autopost" / "channels"
    settings.mkdir(parents=True)
    real_get = autopost.requests.get
    yt.asked = []

    def get(url, **kw):
        yt.asked.append(url.removeprefix(autopost.RAW))
        return real_get(f"{yt.base}/video.mp4", **kw)

    monkeypatch.setattr(autopost.requests, "get", get)

    def run(mode="run", now=NOW, more=None, queue=None, login="UC1", **changes):
        channels = {"one": {**copy.deepcopy(CHANNEL), **changes}, **(more or {})}
        for name, c in channels.items():
            c = dict(c)
            text = json.dumps(c.pop("videos"))
            folder = tmp_path / c["folder"]
            folder.mkdir(exist_ok=True)
            (folder / "queue.json").write_text(queue if queue and name == "one" else text)
            (settings / f"{name}.yml").write_text(yaml.safe_dump(c))
            if login:
                logins.add(tmp_path / "logins.json", name, login, "Test", "refresh", "x")
        args = [mode, "--root", str(tmp_path), "--state", str(tmp_path / "state.json")]
        args += ["--logins", str(tmp_path / "logins.json")]
        code = autopost.main(args, now=now)
        return code, capsys.readouterr().out

    run.root = tmp_path
    run.state = tmp_path / "state.json"
    return run


def times(yt):
    return [(v["snippet"]["title"], v["status"]["publishAt"]) for v in yt.videos]


def test_fills_every_slot_in_order_and_sends_the_whole_file(yt, go):
    code, _ = go()
    assert code == 0
    assert times(yt) == [
        ("Video 0", "2026-12-27T07:30:00Z"),
        ("Video 1", "2026-12-27T14:00:00Z"),
        ("Video 2", "2026-12-28T07:30:00Z"),
        ("Video 3", "2026-12-28T14:00:00Z"),
    ]
    assert all(v["status"]["privacyStatus"] == "private" for v in yt.videos)
    assert all(s["got"] == b"v" * 700_000 for s in yt.sessions.values())
    assert yt.playlist == ["vid0", "vid1", "vid2", "vid3"]
    assert yt.asked == ["/one/v0.mp4", "/one/v1.mp4", "/one/v2.mp4", "/one/v3.mp4"]


def test_second_run_adds_nothing_and_next_day_adds_one_day(yt, go):
    go()
    code, out = go()
    assert (code, len(yt.videos)) == (0, 4)
    go(now=NOW.replace(day=28))
    assert times(yt)[4:] == [
        ("Video 4", "2026-12-29T07:30:00Z"),
        ("Video 5", "2026-12-29T14:00:00Z"),
    ]


def test_plan_uploads_nothing(yt, go):
    code, out = go("plan")
    assert code == 0 and "Video 0" in out
    assert yt.videos == [] and not go.state.exists()


def test_lost_state_does_not_upload_twice(yt, go):
    go()
    go.state.unlink()
    go()
    assert len(yt.videos) == 4


def test_video_deleted_on_youtube_does_not_come_back(yt, go):
    go()
    yt.videos.pop(0)
    go(now=NOW.replace(day=28))
    assert "Video 0" not in [t for t, _ in times(yt)]


def test_video_uploaded_by_hand_is_seen_even_on_an_old_page(yt, go):
    yt.add("VIDEO  0", {"privacyStatus": "public"})
    for n in range(120):
        yt.add(f"Old {n}", {"privacyStatus": "public"})
    yt.add("Mine", {"privacyStatus": "private", "publishAt": "2026-12-27T14:10:00Z"})
    go()
    new = times_of_new(yt, 122)
    assert new[0] == ("Video 1", "2026-12-27T07:30:00Z")
    assert new[1] == ("Video 2", "2026-12-28T07:30:00Z")  # 19:30 on the 27th was taken


def times_of_new(yt, skip):
    return [(v["snippet"]["title"], v["status"]["publishAt"]) for v in yt.videos[skip:]]


def test_time_that_has_passed_is_skipped(yt, go):
    go(now=NOW.replace(hour=7, minute=15))  # 12:45 in India, too close to 13:00
    assert times(yt)[0] == ("Video 0", "2026-12-27T14:00:00Z")


def test_broken_connection_continues_where_it_stopped(yt, go):
    yt.break_puts = 3
    code, _ = go()
    assert code == 0 and len(yt.videos) == 4
    assert all(s["got"] == b"v" * 700_000 for s in yt.sessions.values())


def test_connection_that_never_recovers_gives_up(yt, go):
    yt.break_puts = 10_000
    code, out = go()
    assert code == 1 and "रुक गया" in out


@pytest.mark.parametrize("reason", ["uploadLimitExceeded", "quotaExceeded"])
def test_youtube_limit_stops_with_a_clear_message(yt, go, reason):
    yt.refuse_upload = reason
    code, out = go()
    assert code == 1 and autopost.HELP[reason] in out and not yt.videos


def test_expired_token(yt, go):
    yt.login_ok = False
    code, out = go()
    assert code == 1 and autopost.HELP["invalid_grant"] in out


def test_wrong_channel_uploads_nothing(yt, go):
    code, out = go(channel_id="UC_other")
    assert code == 1 and not yt.videos


def test_rejected_video_stops_posting(yt, go):
    go()
    yt.videos[0]["status"].update(uploadStatus="rejected", rejectionReason="copyright")
    code, out = go(now=NOW.replace(day=28))
    assert code == 1 and "copyright" in out and len(yt.videos) == 4


def test_old_rejected_video_of_the_channel_does_not_stop_posting(yt, go):
    yt.add("Old strike", {"privacyStatus": "public", "uploadStatus": "rejected"})
    assert go()[0] == 0


def test_empty_queue_is_reported(yt, go):
    code, out = go(videos=CHANNEL["videos"][:2])
    assert code == 1 and "वीडियो खत्म" in out and len(yt.videos) == 2


def test_held_video_waits_and_one_channel_does_not_stop_another(yt, go):
    videos = [{**CHANNEL["videos"][0], "status": "hold"}, *CHANNEL["videos"][1:]]
    code, out = go(videos=videos, more={"a": other("a", channel_id="UC_other")})
    assert code == 1 and times(yt)[0][0] == "Video 1" and len(yt.videos) == 4


def test_not_connected_yet_is_not_an_error(yt, go):
    code, out = go(login=None)
    assert code == 0 and "अभी जुड़ा नहीं" in out and not yt.videos


def test_login_of_another_channel_uploads_nothing(yt, go):
    code, _ = go(login="UC_other")
    assert code == 1 and not yt.videos


def test_changed_google_client_is_explained(yt, go, monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "new")
    code, out = go()
    assert code == 1 and "दोबारा जोड़ें" in out


@pytest.mark.parametrize(
    "change",
    [
        {"title": "x" * 101},
        {"title": "a <b>"},
        {"description": "क" * 2000},
        {"tags": [f"long tag {n:03}" for n in range(40)]},
        {"file": "https://other/v.mp4"},
        {"file": "../hacked/v.mp4"},
        {"file": "hacked/v.mp4"},
        {"file": "v.txt"},
        {"file": "v1.mp4"},
        {"title": "video 1"},
    ],
)
def test_bad_queue_is_refused_before_upload(yt, go, change):
    videos = [{**CHANNEL["videos"][0], **change}, *CHANNEL["videos"][1:]]
    assert go(videos=videos)[0] == 1 and not yt.videos


def test_time_without_quotes_is_explained(go):
    code, out = go(times=[1170])
    assert code == 1 and "quotes" in out


def real(name):
    channels = dict(autopost.load_channels(autopost.HERE / "channels"))
    return autopost.with_videos(name, channels[name], autopost.HERE.parent)


def test_real_files_are_valid_and_every_video_exists(capsys):
    assert autopost.main(["validate"]) == 0
    for name in ("entertain-time", "hacked", "tongue-twister"):
        c = real(name)
        for v in c["videos"][:21]:  # newer ones are listed while they are still being made
            assert (autopost.HERE.parent / c["folder"] / v["file"]).is_file()


def test_entertain_time_goes_up_in_the_order_printed_on_the_videos(yt, go):
    videos = real("entertain-time")["videos"]
    assert [autopost.series_number(v) for v in videos] == list(range(1, len(videos) + 1))
    # Number 1 was scheduled by hand for 27 December, 1 pm in India, before this tool existed
    yt.add(videos[0]["title"], {"privacyStatus": "private", "publishAt": "2026-12-27T07:30:00Z"})
    assert go(videos=videos)[0] == 0
    assert times_of_new(yt, 1) == [
        (videos[1]["title"], "2026-12-27T14:00:00Z"),
        (videos[2]["title"], "2026-12-28T07:30:00Z"),
        (videos[3]["title"], "2026-12-28T14:00:00Z"),
    ]


def numbered(n, **changes):
    return {"file": f"{n:02}-x.mp4", "title": f"Story {n}", **changes}


def test_queue_goes_up_by_number_even_when_written_out_of_order(yt, go):
    assert go(videos=[numbered(10), numbered(2), numbered(1), numbered(3)])[0] == 0
    assert [t for t, _ in times(yt)] == ["Story 1", "Story 2", "Story 3", "Story 10"]


@pytest.mark.parametrize("queue", ["[oops", "text", '["text"]', "5", "{}"])
def test_broken_queue_stops_only_its_own_channel(yt, go, queue):
    code, out = go("plan", queue=queue, more={"b": other("b")})
    assert code == 1
    assert "queue.json" in out and "## b" in out and "Queue में बाकी" in out


def test_same_number_twice_uploads_nothing(yt, go):
    code, out = go(videos=[numbered(9), numbered(9, file="09-y.mp4", title="Other")])
    assert code == 1 and "used twice" in out and not yt.videos


@pytest.mark.parametrize("same", [{"channel_id": "UC1"}, {"folder": "one"}, {"queue": "one/queue.json"}])
def test_two_channels_can_never_share_anything(yt, go, same):
    two = {**other("b", channel_id="UC2"), **same}
    code, out = go(channel_id="UC1", more={"b": two})
    assert code == 1 and "have the same" in out and not yt.videos


def test_video_marked_as_sent_in_the_queue_is_never_sent_again(yt, go):
    sent = numbered(1, status="scheduled", video_id="abc", publish_at="2026-12-27T13:00:00+05:30")
    go(videos=[sent, numbered(2, video_id="def"), *[numbered(n) for n in range(3, 8)]])
    assert [t for t, _ in times(yt)] == ["Story 3", "Story 4", "Story 5", "Story 6"]


def test_channel_that_is_off_uploads_nothing_but_can_be_planned(yt, go):
    code, out = go(enabled=False)
    assert code == 0 and not yt.videos
    code, out = go("plan", enabled=False)
    assert code == 0 and "Video 0" in out and not yt.videos


@pytest.fixture
def join(yt, go, capsys):
    (go.root / "autopost" / "channels").mkdir(parents=True, exist_ok=True)

    def run(name):
        rest = ["--root", str(go.root), "--logins", str(go.root / "logins.json")]
        rest += ["--code-file", str(go.root / "code.json")]
        code = connect.main(["code", name, *rest]) or connect.main(["wait", name, *rest])
        return code, capsys.readouterr().out

    return run


def test_connecting_a_new_channel_makes_everything_it_needs(yt, go, join):
    code, out = join(" My New Channel ")
    assert code == 0 and "ABC-DEF" in out and "secret-refresh" not in out
    saved = (go.root / "logins.json").read_text()
    assert "secret-refresh" not in saved
    login = json.loads(saved)["my-new-channel"]
    assert login["channel_id"] == "UC1" and logins.token_of(login, "x") == "secret-refresh"
    settings = dict(autopost.load_channels(go.root / "autopost" / "channels"))["my-new-channel"]
    assert autopost.check_settings("n", settings) == [] and settings["enabled"] is False
    assert autopost.with_videos("n", settings, go.root)["videos"] == []


def test_one_youtube_channel_cannot_get_two_names(yt, join):
    assert join("hacked")[0] == 0
    assert join("tongue-twister")[0] == 1


def test_a_name_cannot_move_to_another_youtube_channel(yt, go, join):
    assert join("hacked")[0] == 0
    yt.channel_id = "UC2"
    before = (go.root / "logins.json").read_text()
    assert join("hacked")[0] == 1 and (go.root / "logins.json").read_text() == before


def test_entertain_time_refuses_any_other_channel(yt, go, join):
    real_file = autopost.HERE / "channels" / "entertain-time.yml"
    (go.root / "autopost" / "channels" / "entertain-time.yml").write_text(real_file.read_text())
    assert join("entertain-time")[0] == 1 and not (go.root / "logins.json").exists()
    yt.channel_id = "UChh9Wvx6RdkfbbWqqSG72bA"
    assert join("entertain-time")[0] == 0


@pytest.mark.parametrize("name", ["", "हैक्ड", "../..", "videos"])
def test_bad_names(join, name):
    assert join(name)[0] == 1


def test_state_survives_between_runs_in_a_sparse_checkout(tmp_path):
    """The list of uploaded videos is what stops double posts, so rehearse it with real git."""

    def sh(command, where, **env):
        env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", **env}
        subprocess.run(["bash", "-ec", command], cwd=where, env=env, check=True, capture_output=True)

    who = "git config user.name a; git config user.email a@a;"
    sh("git init -q --bare r.git; git init -q -b main seed", tmp_path)
    sh(f"{who} echo x > queue.json; git add .; git commit -qm x; git push ../r.git main", tmp_path / "seed")
    script = autopost.HERE / "state.sh"
    for run in (1, 2, 3):
        work, temp = tmp_path / f"work{run}", tmp_path / f"temp{run}"
        temp.mkdir()
        sh(f"git clone -q --no-checkout -b main r.git {work}", tmp_path)
        sh(f"{who} git config core.sparseCheckout true; echo /queue.json > .git/info/sparse-checkout; git checkout", work)
        sh(f"bash {script} open", work, RUNNER_TEMP=str(temp))
        files = sorted(p.name for p in (temp / "state").iterdir())
        assert files == [[], ["state.json"], ["logins.json", "state.json"]][run - 1]
        if run == 2:
            assert (temp / "state" / "state.json").read_text() == "first"
        (temp / "state" / ["state.json", "logins.json", "state.json"][run - 1]).write_text("first")
        sh(f"bash {script} save", work, RUNNER_TEMP=str(temp))
    out = subprocess.check_output(["git", "rev-list", "--count", "autopost-state"], cwd=tmp_path / "r.git")
    assert int(out) == 2  # the third run changed nothing
