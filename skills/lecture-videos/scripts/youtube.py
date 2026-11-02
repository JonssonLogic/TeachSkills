#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["google-api-python-client>=2.100", "google-auth-oauthlib>=1.0", "pyyaml>=6"]
# ///
"""YouTube for the lecture-videos skill: sign-in, playlists, uploads, status.

    python youtube.py auth [--client-secret FILE]
    python youtube.py whoami
    python youtube.py playlists
    python youtube.py playlist-create --title T [--description D] [--privacy P]
    python youtube.py upload [--only STEM ...] [--dry-run] [--force]
    python youtube.py adopt [--only STEM ...]
    python youtube.py update --only STEM ...
    python youtube.py status
    python youtube.py selftest [--keep]

auth             sign in once: a browser opens, where the teacher lets this tool manage the
                 channel. Needs the OAuth client file from the one-time setup.
whoami           the channel the saved sign-in belongs to.
playlists        the channel's playlists: id, privacy, number of videos, title.
playlist-create  a new playlist (default: the upload privacy). With a course file that has no
                 playlist yet, its id is recorded there.
upload           every planned video in the course file that the teacher has approved
                 (videos.py apply or approve): checked by videos.py's rules, remuxed to MP4 if
                 needed (ffmpeg, lossless), uploaded with its title, description and settings,
                 and added to the course playlist. The course file is updated after each video,
                 so an interrupted run can simply be run again. --dry-run shows what would be
                 sent, without signing in.
adopt            approved planned videos that were uploaded another way (YouTube Studio): finds
                 them among the latest uploads by file name or title, sets their title,
                 description and settings, and adds them to the playlist.
update           sends the corrected, approved title and description of the named uploaded videos
                 (--only, required) to YouTube. It reads each video first and leaves everything
                 else as it is there: privacy, category, tags, languages, edits made in YouTube
                 Studio.
status           YouTube's view of the uploaded videos: processing, privacy, problems.
selftest         uploads a 10-second test clip as unlisted, checks that YouTube keeps it
                 unlisted, and deletes it (--keep keeps it). Run it once after the setup.

All commands except auth, whoami, playlists and selftest read --course-file (default:
lecture-videos.json in the current folder). The OAuth client (client_secret.json) lives in the
teacher's private folder for this skill (local-config.json says where) unless preferences.md
sets lecture_videos.client_secret. The sign-in (token) stays on this computer, in
~/.claude/teachskills-secrets/lecture-videos/.

Exit code 1 on an error, otherwise 0.
"""
import argparse
import datetime as dt
import http.client
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import videos  # noqa: E402  the course file, the settings and the checks

try:
    import httplib2
    from google.auth.exceptions import RefreshError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
except ImportError as e:  # pragma: no cover
    MISSING = str(e)

    class HttpError(Exception):
        """Stands in for googleapiclient's, so that the except clauses still compile."""

    RETRIABLE = (OSError, http.client.HTTPException)
else:
    MISSING = None
    RETRIABLE = (OSError, http.client.HTTPException, httplib2.HttpLib2Error)

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]
TOKEN = Path.home() / ".claude" / "teachskills-secrets" / videos.SKILL / "youtube-token.json"
UPLOADABLE = {".mp4", ".mov", ".m4v", ".webm", ".avi", ".wmv", ".flv", ".mpg", ".mpeg"}
CHUNK = 32 * 1024 * 1024            # a multiple of 256 KB, as resumable uploads require
RETRY_STATUS = {500, 502, 503, 504}
MAX_RETRIES = 10

HINTS = {
    "quotaExceeded": "The project's daily quota is used up; it resets at midnight Pacific time.",
    "uploadLimitExceeded": "The channel has reached YouTube's upload limit for now; try later.",
    "youtubeSignupRequired": "This Google account has no YouTube channel. Run auth again and "
                             "choose the account (or Brand Account) that owns the channel.",
    "insufficientPermissions": "The saved sign-in lacks a permission: run auth again.",
    "forbidden": "YouTube refused: is the saved sign-in for the channel that owns the playlist "
                 "or video (whoami)?",
    "playlistNotFound": "The course file's playlist is not one of this channel's playlists "
                        "(see: youtube.py playlists).",
    "videoNotFound": "The video is not on the channel any more (deleted?).",
    "invalidTitle": "YouTube rejected the title: at most 100 characters, no < or >.",
    "invalidDescription": "YouTube rejected the description: at most 5000 bytes, no < or >.",
    "accessNotConfigured": "The YouTube Data API v3 is not enabled in the Google Cloud project "
                           "(the skill's reference/setup.md, step 2).",
}


class Stop(Exception):
    """An error to report to the teacher; the command then exits with code 1."""


def need_google():
    if MISSING:
        raise Stop(f"youtube.py needs Google's client libraries ({MISSING}). Run it with "
                   f"'uv run youtube.py ...', which provides them, or install them: "
                   f"python -m pip install google-api-python-client google-auth-oauthlib")


def say(message):
    print(message, flush=True)


def explain(error):
    reason, message = "", str(error)
    try:
        body = json.loads(error.content.decode("utf-8")).get("error", {})
        message = body.get("message", message)
        reason = (body.get("errors") or [{}])[0].get("reason", "")
    except (AttributeError, ValueError):
        pass
    status = getattr(getattr(error, "resp", None), "status", "?")
    text = f"YouTube said: HTTP {status} {reason}: {message}".rstrip(": ")
    return text + (f"\n{HINTS[reason]}" if reason in HINTS else "")


# ---------------------------------------------------------------------------
# Sign-in

def client_secret_path(args, settings):
    if getattr(args, "client_secret", None):
        return Path(args.client_secret)
    if settings.get("client_secret"):
        return Path(settings["client_secret"]).expanduser()
    return videos.private_folder() / "client_secret.json"


def save_token(creds, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(creds.to_json(), encoding="utf-8")
    if os.name != "nt":
        path.chmod(0o600)


def credentials(args, settings, interactive=False):
    need_google()
    token = Path(args.token) if args.token else TOKEN
    creds = None
    if token.is_file():
        try:
            creds = Credentials.from_authorized_user_file(str(token), SCOPES)
        except (OSError, ValueError) as e:
            print(f"note: cannot read the saved sign-in ({e}).", file=sys.stderr)
    if creds and creds.valid:
        return creds
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            save_token(creds, token)
            return creds
        except RefreshError as e:
            if not interactive:
                raise Stop(f"The saved sign-in has run out ({e}). While the Google app's "
                           f"publishing status is 'Testing', Google ends a sign-in after 7 days "
                           f"(reference/setup.md). Sign in again: youtube.py auth")
    if not interactive:
        raise Stop("Not signed in to YouTube yet. Run: youtube.py auth "
                   "(the one-time setup is in the skill's reference/setup.md)")
    secret = client_secret_path(args, settings)
    if not secret.is_file():
        raise Stop(f"No OAuth client file at {secret}. Download it from the Google Cloud console "
                   f"(reference/setup.md, step 4) and save it there, or pass --client-secret.")
    flow = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES)
    say("A browser window opens. Sign in with the Google account that owns the channel, choose "
        "the channel if asked, and allow access. (Google warns that it hasn't verified the app: "
        "choose Continue, or Advanced and then Go to ..., since this is your own app.)")
    try:
        creds = flow.run_local_server(
            port=0, prompt="consent", timeout_seconds=600,
            authorization_prompt_message="If no browser opened, open this address: {url}",
            success_message="Signed in. You can close this window and go back to Claude Code.")
    except AttributeError:  # the local server timed out without an answer
        creds = None
    if not creds:
        raise Stop("The sign-in was not completed (cancelled or timed out). Run auth again.")
    save_token(creds, token)
    return creds


def service(args, settings):
    return build("youtube", "v3", credentials=credentials(args, settings), cache_discovery=False)


def my_channel(yt):
    items = yt.channels().list(part="snippet,contentDetails", mine=True).execute().get("items")
    if not items:
        raise Stop(HINTS["youtubeSignupRequired"])
    return items[0]


# ---------------------------------------------------------------------------
# Videos

def video_body(v, course, settings):
    language = course.get("language") or "en"
    body = {
        "snippet": {"title": v["title"], "description": v.get("description", ""),
                    "categoryId": str(settings["category"]),
                    "defaultLanguage": language, "defaultAudioLanguage": language},
        "status": {"privacyStatus": v.get("privacy") or settings["privacy"],
                   "selfDeclaredMadeForKids": bool(settings["made_for_kids"]),
                   "embeddable": True, "license": "youtube", "containsSyntheticMedia": False},
    }
    if v.get("tags"):
        body["snippet"]["tags"] = list(v["tags"])
    recorded = videos.parse_recorded(v.get("recorded"))
    if recorded:
        body["recordingDetails"] = {"recordingDate": recorded.astimezone().isoformat()}
    return body


SNIPPET_FIELDS = ("title", "description", "categoryId", "tags", "defaultLanguage",
                  "defaultAudioLanguage")


def corrected_snippet(current, v, course, settings):
    """The snippet `update` sends: the video's current one on YouTube (videos.update clears every
    field it is not sent) with the course file's title and description, and its tags if it has
    any. The course language goes in only where YouTube has none; left out, YouTube fills in
    en-US."""
    snippet = {k: current[k] for k in SNIPPET_FIELDS if k in current}
    snippet["title"] = v["title"]
    if v.get("description"):
        snippet["description"] = v["description"]
    if v.get("tags"):
        snippet["tags"] = list(v["tags"])
    language = course.get("language") or "en"
    for key in ("defaultLanguage", "defaultAudioLanguage"):
        snippet.setdefault(key, language)
    snippet.setdefault("categoryId", str(settings["category"]))
    return snippet


def prepare(source):
    """The file to upload, and a temporary folder to delete afterwards (or None).

    MKV (OBS's default) is not on YouTube's list of formats, so it is remuxed to MP4 first:
    the streams are copied, not re-encoded."""
    if source.suffix.lower() in UPLOADABLE:
        return source, None
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        say(f"  note: ffmpeg not found, so {source.suffix} is uploaded as it is")
        return source, None
    folder = Path(tempfile.mkdtemp(prefix="lecture-videos-"))
    target = folder / (source.stem + ".mp4")
    say("  remuxing to MP4 (lossless) ...")
    result = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(source),
                             "-map", "0:v:0", "-map", "0:a:0?", "-c", "copy",
                             "-movflags", "+faststart", str(target)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0 or not target.is_file():
        shutil.rmtree(folder, ignore_errors=True)
        say(f"  note: remuxing failed ({result.stderr.strip()[:200]}); uploading "
            f"{source.name} as it is")
        return source, None
    return target, folder


def upload_file(yt, path, body):
    """Uploads one file (resumable, with retries) and returns YouTube's video resource."""
    mimetype = "video/mp4" if path.suffix.lower() == ".mp4" else "application/octet-stream"
    media = MediaFileUpload(str(path), mimetype=mimetype, chunksize=CHUNK, resumable=True)
    try:
        request = yt.videos().insert(part=",".join(body), body=body, media_body=media,
                                     notifySubscribers=False)
        size = videos.size_text(path.stat().st_size)
        response, retries, shown = None, 0, -1
        while response is None:
            try:
                status, response = request.next_chunk()
                retries = 0
                if status and int(status.progress() * 100) != shown:
                    shown = int(status.progress() * 100)
                    say(f"  {shown} % of {size}")
                continue
            except HttpError as e:
                if e.resp.status not in RETRY_STATUS:
                    raise
                problem = f"HTTP {e.resp.status}"
            except RETRIABLE as e:
                problem = repr(e)
            retries += 1
            if retries > MAX_RETRIES:
                raise Stop(f"The upload failed {MAX_RETRIES} times in a row ({problem}). Run upload "
                           f"again; this video starts over, the finished ones are kept.")
            wait = 1 + random.random() * min(64, 2 ** retries)
            say(f"  {problem}; trying again in {wait:.0f} s")
            time.sleep(wait)
    finally:
        media.stream().close()  # Windows cannot delete the temporary MP4 while it is open
    if "id" not in response:
        raise Stop(f"YouTube's answer has no video id: {response}")
    return response


def add_to_playlist(yt, playlist, video_id):
    item = yt.playlistItems().insert(part="snippet", body={"snippet": {
        "playlistId": playlist, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}
    ).execute()
    return item["id"]


def recent_uploads(yt, count=50):
    """The channel's latest uploads: [{id, title, file, privacy}], newest first."""
    uploads = my_channel(yt)["contentDetails"]["relatedPlaylists"]["uploads"]
    try:
        items = yt.playlistItems().list(part="snippet", playlistId=uploads,
                                        maxResults=count).execute().get("items", [])
    except HttpError as e:
        if e.resp.status == 404:  # a channel without uploads has no uploads playlist yet
            return []
        raise
    ids = [i["snippet"]["resourceId"]["videoId"] for i in items]
    if not ids:
        return []
    found = {i["id"]: i for i in yt.videos().list(part="snippet,status,fileDetails",
                                                  id=",".join(ids)).execute().get("items", [])}
    result = []
    for video_id in ids:
        item = found.get(video_id)
        if item:
            result.append({"id": video_id, "title": item["snippet"]["title"],
                           "file": item.get("fileDetails", {}).get("fileName", ""),
                           "privacy": item["status"]["privacyStatus"]})
    return result


def record_upload(v, video_id):
    v.update(status="uploaded", video_id=video_id, url=videos.WATCH + video_id,
             uploaded=dt.datetime.now().isoformat(timespec="seconds"))


def privacy_warning(v, asked, got):
    if got != asked:
        say(f"  WARNING: YouTube made this video {got}, not {asked}. YouTube may be restricting "
            f"uploads from this API project: stop, and see 'If uploads come back private' in "
            f"the skill's reference/setup.md.")


# ---------------------------------------------------------------------------
# Commands

def approved_only(todo, named):
    """The videos the teacher has approved. Stops if the teacher named one that isn't."""
    waiting = [videos.stem_of(v) for v in todo if not videos.is_approved(v)]
    if waiting and named:
        raise Stop(f"Not approved by the teacher (or changed since): {', '.join(waiting)}. Show "
                   f"them on the review page (videos.py review-page) and apply the answer "
                   f"(videos.py apply); if the teacher approved them in the chat, run "
                   f"videos.py approve --only ...")
    if waiting:
        say(f"Waiting for the teacher's approval, so left for now: {', '.join(waiting)}")
    return [v for v in todo if videos.is_approved(v)]


def load(args, status, files=True):
    """Settings, course file path, course data, and the approved videos with this status that
    the command works on. Stops if the course file or one of those videos has an error."""
    settings, _ = videos.load_settings()
    cpath = videos.course_path(args.course_file)
    data = videos.load_course(cpath)
    todo = approved_only(chosen(data, status, args.only), bool(args.only))
    mine = {"course file"} | {videos.stem_of(v) for v in todo}
    issues = [i for i in videos.check_course(data, cpath, settings, files=files) if i[1] in mine]
    if any(level == "ERROR" for level, _, _ in issues):
        videos.print_issues(issues, cpath.name)
        sys.stdout.flush()
        raise Stop("Fix the errors in the course file first (videos.py check).")
    return settings, cpath, data, todo


def chosen(data, status, only):
    selected = [v for v in videos.course_videos(data) if v.get("status") == status]
    if only:
        stems = {videos.stem_of(v) for v in selected}
        unknown = sorted(set(only) - stems)
        if unknown:
            raise Stop(f"Not {status} in the course file: {', '.join(unknown)}")
        selected = [v for v in selected if videos.stem_of(v) in only]
    return sorted(selected, key=lambda v: str(v.get("recorded", "")))


def cmd_auth(args):
    settings, _ = videos.load_settings()
    creds = credentials(args, settings, interactive=True)
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    channel = my_channel(yt)
    say(f"Signed in to the channel \"{channel['snippet']['title']}\" ({channel['id']}). "
        f"The sign-in is saved in {Path(args.token) if args.token else TOKEN}.")


def cmd_whoami(args):
    settings, _ = videos.load_settings()
    channel = my_channel(service(args, settings))
    custom = channel["snippet"].get("customUrl")
    say(f"Channel: {channel['snippet']['title']} ({channel['id']})"
        + (f", https://www.youtube.com/{custom}" if custom else ""))
    say(f"Sign-in: {Path(args.token) if args.token else TOKEN}")


def cmd_playlists(args):
    settings, _ = videos.load_settings()
    yt = service(args, settings)
    request = yt.playlists().list(part="snippet,status,contentDetails", mine=True, maxResults=50)
    count = 0
    while request is not None:
        response = request.execute()
        for p in response.get("items", []):
            say(f"  {p['id']}  {p['status']['privacyStatus']:<8} "
                f"{p['contentDetails']['itemCount']:>4}  {p['snippet']['title']}")
            count += 1
        request = yt.playlists().list_next(request, response)
    say(f"{count} playlist(s)")


def cmd_playlist_create(args):
    settings, _ = videos.load_settings()
    cpath = videos.course_path(args.course_file)
    data = videos.load_course(cpath, required=False)
    snippet = {"title": args.title, "description": args.description or ""}
    if data and data.get("language"):
        snippet["defaultLanguage"] = data["language"]
    yt = service(args, settings)
    playlist = yt.playlists().insert(part="snippet,status", body={
        "snippet": snippet, "status": {"privacyStatus": args.privacy or settings["privacy"]}}
    ).execute()
    say(f"Created the playlist \"{args.title}\": {playlist['id']} "
        f"({playlist['status']['privacyStatus']})")
    if data is not None:
        if data.get("playlist"):
            say(f"The course file already has the playlist {data['playlist']}; left unchanged.")
        else:
            data["playlist"] = playlist["id"]
            videos.save_course(cpath, data)
            say(f"Recorded in {cpath.name}.")


def cmd_upload(args):
    settings, cpath, data, todo = load(args, "planned")
    playlist = data.get("playlist")
    if not playlist:
        raise Stop("The course file has no playlist. Choose one (youtube.py playlists) or create "
                   "one (youtube.py playlist-create --title ...), then run upload again.")
    if args.dry_run:
        for v in todo:
            source = videos.resolve(cpath.parent, v["recording"])
            remux = source.suffix.lower() not in UPLOADABLE
            say(f"{videos.stem_of(v)}: {source.name}" + (" (remuxed to MP4 first)" if remux else ""))
            say(json.dumps(video_body(v, data, settings), ensure_ascii=False, indent=2))
        say(f"Dry run: {len(todo)} video(s) would be uploaded and added to the playlist "
            f"{playlist}. Nothing was sent.")
        return
    yt = service(args, settings)
    for v in videos.course_videos(data):  # finish what an interrupted run left
        if v.get("status") == "uploaded" and v.get("video_id") and not v.get("playlist_item"):
            v["playlist_item"] = add_to_playlist(yt, playlist, v["video_id"])
            videos.save_course(cpath, data)
            say(f"{videos.stem_of(v)}: added to the playlist (left over from an earlier run)")
    if not todo:
        say("Nothing to upload: no planned video that the teacher has approved.")
        return
    existing = {u["title"]: u["id"] for u in recent_uploads(yt)}
    for n, v in enumerate(todo, 1):
        stem = videos.stem_of(v)
        if v["title"] in existing and not args.force:
            raise Stop(f"{stem}: the channel already has a video with this title "
                       f"({videos.WATCH}{existing[v['title']]}). If it is this recording, run "
                       f"'youtube.py adopt --only \"{stem}\"' instead; if not, change the title, "
                       f"or run upload with --force.")
        say(f"[{n}/{len(todo)}] {stem}: {v['title']}")
        upload, folder = prepare(videos.resolve(cpath.parent, v["recording"]))
        body = video_body(v, data, settings)
        try:
            response = upload_file(yt, upload, body)
        finally:
            if folder:
                shutil.rmtree(folder, ignore_errors=True)
        record_upload(v, response["id"])
        videos.save_course(cpath, data)
        privacy_warning(v, body["status"]["privacyStatus"],
                        response.get("status", {}).get("privacyStatus"))
        v["playlist_item"] = add_to_playlist(yt, playlist, response["id"])
        videos.save_course(cpath, data)
        say(f"  done: {v['url']} (in the playlist)")
    say(f"Uploaded {len(todo)} video(s). YouTube needs a few minutes to process them, longer for "
        f"HD; 'youtube.py status' shows how far it has come.")


def cmd_adopt(args):
    settings, cpath, data, todo = load(args, "planned", files=False)
    playlist = data.get("playlist")
    if not todo:
        say("Nothing to adopt: no planned video that the teacher has approved.")
        return
    yt = service(args, settings)
    uploads = recent_uploads(yt)
    for v in todo:
        stem = videos.stem_of(v)
        match = next((u for u in uploads if Path(u["file"]).stem == stem
                      or u["title"] in (stem, v["title"])), None)
        if not match:
            say(f"{stem}: not among the channel's latest {len(uploads)} uploads")
            continue
        body = video_body(v, data, settings)
        yt.videos().update(part=",".join(body), body={"id": match["id"], **body}).execute()
        record_upload(v, match["id"])
        if playlist:
            v["playlist_item"] = add_to_playlist(yt, playlist, match["id"])
        videos.save_course(cpath, data)
        say(f"{stem}: {v['url']} now has its title, description and settings"
            + (", and is in the playlist" if playlist else ""))


def cmd_update(args):
    if not args.only:
        raise Stop("Name the videos to correct: youtube.py update --only STEM ... (update never "
                   "changes every video in the course at once).")
    settings, cpath, data, todo = load(args, "uploaded", files=False)
    yt = service(args, settings)
    ids = [v["video_id"] for v in todo if v.get("video_id")]
    current = {}
    for k in range(0, len(ids), 50):
        response = yt.videos().list(part="snippet", id=",".join(ids[k:k + 50])).execute()
        current.update((item["id"], item["snippet"]) for item in response.get("items", []))
    gone = [videos.stem_of(v) for v in todo if v.get("video_id") not in current]
    if gone:
        raise Stop(f"Not on the channel (deleted?), so nothing was sent: {', '.join(gone)}")
    sent = 0
    for v in todo:
        old = current[v["video_id"]]
        new = corrected_snippet(old, v, data, settings)
        changed = [k for k in SNIPPET_FIELDS if new.get(k) != old.get(k)]
        if not changed:
            say(f"{videos.stem_of(v)}: already up to date on YouTube")
            continue
        yt.videos().update(part="snippet", body={"id": v["video_id"], "snippet": new}).execute()
        say(f"{videos.stem_of(v)}: {', '.join(changed)} sent to {v['url']}")
        sent += 1
    say(f"Updated {sent} video(s); everything else on YouTube is as it was.")


def cmd_status(args):
    settings, _ = videos.load_settings()
    cpath = videos.course_path(args.course_file)
    data = videos.load_course(cpath)
    done = [v for v in videos.course_videos(data) if v.get("status") == "uploaded"
            and v.get("video_id")]
    if not done:
        say("No uploaded videos in the course file yet.")
        return
    yt = service(args, settings)
    found = {}
    for i in range(0, len(done), 50):
        ids = ",".join(v["video_id"] for v in done[i:i + 50])
        for item in yt.videos().list(part="status,processingDetails", id=ids).execute().get("items", []):
            found[item["id"]] = item
    for v in done:
        item = found.get(v["video_id"])
        if not item:
            say(f"  {videos.stem_of(v):<22} NOT FOUND on YouTube (deleted?)  {v['url']}")
            continue
        status = item["status"]
        processing = item.get("processingDetails", {}).get("processingStatus", "?")
        problem = status.get("failureReason") or status.get("rejectionReason") or ""
        expected = v.get("privacy") or settings["privacy"]
        if status["privacyStatus"] != expected:
            problem = (problem + "; " if problem else "") + f"privacy is not {expected}"
        say(f"  {videos.stem_of(v):<22} {status['uploadStatus']:<9} {processing:<10} "
            f"{status['privacyStatus']:<8} {v['url']}  {problem}")


def cmd_selftest(args):
    settings, _ = videos.load_settings()
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise Stop("selftest needs ffmpeg to make its test clip.")
    folder = Path(tempfile.mkdtemp(prefix="lecture-videos-selftest-"))
    clip = folder / "lecture-videos-selftest.mp4"
    try:
        for codec in (["-c:v", "libx264", "-pix_fmt", "yuv420p"], ["-c:v", "mpeg4", "-q:v", "5"]):
            result = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                                     "-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=10",
                                     "-f", "lavfi", "-i", "sine=frequency=440:duration=10",
                                     *codec, "-c:a", "aac", "-shortest", str(clip)],
                                    capture_output=True, text=True, encoding="utf-8",
                                    errors="replace")
            if result.returncode == 0:
                break
        else:
            raise Stop(f"ffmpeg could not make the test clip: {result.stderr.strip()[:300]}")
        yt = service(args, settings)
        body = {"snippet": {"title": "lecture-videos selftest (safe to delete)",
                            "description": "A 10-second test upload from the lecture-videos skill.",
                            "categoryId": str(settings["category"])},
                "status": {"privacyStatus": "unlisted",
                           "selfDeclaredMadeForKids": bool(settings["made_for_kids"])}}
        say("Uploading a 10-second test clip as unlisted ...")
        response = upload_file(yt, clip, body)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    video_id = response["id"]
    time.sleep(5)
    items = yt.videos().list(part="status", id=video_id).execute().get("items", [])
    privacy = items[0]["status"]["privacyStatus"] if items else \
        response.get("status", {}).get("privacyStatus")
    if privacy == "unlisted":
        say("OK: YouTube kept the test video unlisted, so uploads from your API project work.")
    else:
        say(f"PROBLEM: YouTube made the test video {privacy}, not unlisted. Uploads from this API "
            f"project are restricted: see 'If uploads come back private' in reference/setup.md.")
    if args.keep:
        say(f"Kept: {videos.WATCH}{video_id}")
    else:
        yt.videos().delete(id=video_id).execute()
        say("The test video is deleted.")
    if privacy != "unlisted":
        raise Stop("selftest failed")


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name, func, help_text, course=True):
        p = sub.add_parser(name, help=help_text, description=help_text)
        p.add_argument("--token", help=f"the saved sign-in (default: {TOKEN})")
        if course:
            p.add_argument("--course-file", help=f"the course file (default: ./{videos.COURSE_FILE})")
        p.set_defaults(func=func)
        return p

    p = command("auth", cmd_auth, "sign in to YouTube (opens a browser)", course=False)
    p.add_argument("--client-secret", help="the OAuth client file from the Google Cloud console")
    command("whoami", cmd_whoami, "the channel the saved sign-in belongs to", course=False)
    command("playlists", cmd_playlists, "list the channel's playlists", course=False)
    p = command("playlist-create", cmd_playlist_create, "create a playlist")
    p.add_argument("--title", required=True)
    p.add_argument("--description")
    p.add_argument("--privacy", choices=videos.PRIVACY, help="default: the upload privacy")
    p = command("upload", cmd_upload, "upload the approved planned videos")
    p.add_argument("--only", nargs="+", metavar="STEM", help="only these recordings (file name "
                                                             "without extension)")
    p.add_argument("--dry-run", action="store_true", help="show what would be sent; send nothing")
    p.add_argument("--force", action="store_true", help="upload even if the title exists")
    p = command("adopt", cmd_adopt, "take over planned videos uploaded in YouTube Studio")
    p.add_argument("--only", nargs="+", metavar="STEM")
    p = command("update", cmd_update, "send corrected titles and descriptions")
    p.add_argument("--only", nargs="+", metavar="STEM", help="the uploaded recordings to correct "
                                                             "(required)")
    command("status", cmd_status, "YouTube's view of the uploaded videos")
    p = command("selftest", cmd_selftest, "upload, check and delete a test clip", course=False)
    p.add_argument("--keep", action="store_true", help="keep the test video")
    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        args.func(args)
    except Stop as e:
        print(f"ERROR  {e}", file=sys.stderr)
        return 1
    except HttpError as e:
        print(f"ERROR  {explain(e)}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"ERROR  {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Stopped. Run the command again to continue.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
