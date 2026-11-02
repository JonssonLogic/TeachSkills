#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6"]
# ///
"""The offline half of the lecture-videos skill: recordings, the course file, review, Canvas pages.

    python videos.py recordings [--dir DIR] [--since YYYY-MM-DD | --days N | --all] [--json]
    python videos.py check [--no-files]
    python videos.py review-page [--only STEM ...] [--all] [--out PAGE.html] [--open]
    python videos.py apply REVIEW.txt
    python videos.py approve (--only STEM ... | --all)
    python videos.py pdf SLIDES.pdf --page PAGE.qmd [--replace] [--canvas-dir DIR]
    python videos.py check-page PAGE.qmd [PAGE.qmd ...] [--no-files]
    python videos.py status

recordings   the recordings in the recordings folder, with date, weekday, ISO week, start,
             length, transcript and status in the course file. Default: the last 14 days.
check        validate the course file: YouTube's limits on titles and descriptions, the
             chapter rules, the title pattern and kinds, and the files each video needs.
review-page  an HTML page with the drafted videos that are not approved yet, where the
             teacher approves, edits and comments, then copies the review for the chat.
apply        apply that review (a file, or - for stdin) to the course file: edits, approvals,
             "not now"; prints the comments to act on.
approve      approve planned videos when the teacher approved them in the chat instead.
pdf          copy a slide PDF into the CQS course's files/ folder under a link-safe name, and
             print the link to use from PAGE.
check-page   check a Canvas video page: weekday and week labels against the dates, links to
             local files, and uploaded videos that are not linked yet.
status       what is planned (approved or not), uploaded, skipped, and not yet linked.

All commands take --course-file (default: lecture-videos.json in the current folder). Settings
come from the teacher's preferences.md, the frontmatter block lecture_videos:, found through
local-config.json in the skill folder (written by the install script), else in
~/.claude/teachskills/lecture-videos/. --no-preferences uses the core defaults.

An approval is a fingerprint of the video's texts and files: changing any of them after the
teacher approved makes the video unapproved again, and youtube.py uploads only approved videos.

Exit code 1 if a check finds an ERROR, otherwise 0.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import webbrowser
from pathlib import Path
from urllib.parse import unquote

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("videos.py needs PyYAML. Run it with 'uv run videos.py ...', which provides it, "
             "or install it for this Python: python -m pip install pyyaml")

SKILL = "lecture-videos"
SCHEMA = "lecture-videos/1"
COURSE_FILE = "lecture-videos.json"
REVIEW_PAGE = "lecture-videos-review.html"
WATCH = "https://www.youtube.com/watch?v="
STATUSES = ("planned", "uploaded", "skipped")
PRIVACY = ("unlisted", "private", "public")
VIDEO_SUFFIXES = {".mkv", ".mp4", ".mov", ".m4v", ".webm", ".avi", ".flv", ".ts", ".wmv",
                  ".mpg", ".mpeg"}

# The core defaults; the teacher's preferences.md can change them (lecture_videos: block).
CORE_SETTINGS = {
    "recordings_dir": None,
    "transcripts_dir": "transcriptions",     # relative to the course folder
    "privacy": "unlisted",
    "category": 27,                          # Education
    "made_for_kids": False,
    "title": "{course} - {kind} - {topic}",
    "kinds": None,                           # None: KINDS for the course language
    "chapters": True,
    "client_secret": None,                   # None: client_secret.json in the private folder
}
KINDS = {
    "sv": ["Föreläsning", "Räkneexempel", "Genomgång"],
    "en": ["Lecture", "Worked example", "Tutorial"],
}
WEEKDAYS = {
    "sv": ["måndag", "tisdag", "onsdag", "torsdag", "fredag", "lördag", "söndag"],
    "en": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"],
}
WEEK_WORD = {"sv": "Vecka", "en": "Week"}

# YouTube's limits (the videos resource): a title of at most 100 characters, a description of
# at most 5000 bytes, and neither may contain < or >.
TITLE_MAX = 100
DESCRIPTION_MAX_BYTES = 5000
SUMMARY_MAX = 500            # the first paragraph of the description: "short" (core guideline)

# OBS's default file name: "2026-09-08 10-15-02.mkv" (also with _ or T between date and time).
STAMP = re.compile(r"(\d{4})-(\d{2})-(\d{2})[ _T](\d{2})[-.:](\d{2})[-.:](\d{2})")
CHAPTER_LINE = re.compile(r"^\s*((?:\d{1,2}:)?\d{1,2}:\d{2})\s+(\S.*)$")
LANGUAGE = re.compile(r"[a-z]{2,3}(?:-[A-Za-z]{2,4})?")
PLAYLIST_ID = re.compile(r"[A-Za-z0-9_-]{13,64}")
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
YOUTUBE_LINK = re.compile(r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube(?:-nocookie)?\.com/embed/)"
                          r"([A-Za-z0-9_-]{11})")
MD_LINK = re.compile(r"\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
WEEK_LABEL = re.compile(r"^\W*(?:vecka|week)\s+(\d{1,2})\W*$", re.I)
DAY_LABEL = re.compile(r"^\W*([^\W\d_]+)\.?\s+(\d{1,2})/(\d{1,2})\W*$")

# The review text that the review page copies (see reference/review.md).
REVIEW_HEAD = re.compile(r"^###\s+(.+?)\s*[·:–-]\s*(Godkänn|Ändra|Inte nu)\s*$", re.I)
REVIEW_OTHER = re.compile(r"^###\s+Övrigt\s*$", re.I)
REVIEW_FIELD = re.compile(r"^(Titel|Beskrivning|Bilder|Kommentar)\s*:\s?(.*)$", re.I)
REVIEW_CHOICE = {"godkänn": "approve", "ändra": "change", "inte nu": "skip"}


def note(message):
    print(f"note: {message}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Settings: the core defaults, then the teacher's preferences.md

def skill_folder():
    return Path(__file__).resolve().parents[1]


def local_config():
    """local-config.json in the skill folder (written by the install script), or {}."""
    path = skill_folder() / "local-config.json"
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {path}: {e}")


def private_folder():
    """The teacher's private folder for this skill: preferences, feedback log, OAuth client."""
    private = local_config().get("private_dir")
    base = Path(private) if private else Path.home() / ".claude" / "teachskills"
    return base / SKILL


def find_preferences():
    path = local_config().get("preferences")
    if path:
        if Path(path).is_file():
            return Path(path)
        note(f"local-config.json names {path}, which does not exist; using the core defaults.")
        return None
    path = private_folder() / "preferences.md"
    return path if path.is_file() else None


def word_lists_problem(kinds):
    lists = kinds.values() if isinstance(kinds, dict) else [kinds]
    return not all(isinstance(k, list) and k and all(isinstance(w, str) and w.strip() for w in k)
                   for k in lists)


def settings_problem(s):
    """The first invalid setting as 'key: why', or None."""
    if s["privacy"] not in PRIVACY:
        return f"privacy: {s['privacy']!r} is not one of {', '.join(PRIVACY)}"
    if isinstance(s["category"], bool) or not str(s["category"]).isdigit():
        return f"category: {s['category']!r} is not a YouTube category number (27 = Education)"
    for key in ("made_for_kids", "chapters"):
        if not isinstance(s[key], bool):
            return f"{key}: {s[key]!r} is not true or false"
    if not isinstance(s["title"], str) or "{topic}" not in s["title"]:
        return f"title: {s['title']!r} must be a pattern with {{topic}}"
    unknown = set(re.findall(r"{(\w+)}", s["title"])) - {"course", "year", "kind", "topic"}
    if unknown:
        return (f"title: unknown placeholder {{{sorted(unknown)[0]}}}; use {{course}}, {{year}}, "
                f"{{kind}}, {{topic}}")
    if s["kinds"] is not None and word_lists_problem(s["kinds"]):
        return "kinds: must be a list of words, or one list per language (sv: [...], en: [...])"
    for key in ("recordings_dir", "client_secret"):
        if s[key] is not None and not isinstance(s[key], str):
            return f"{key}: must be a path in quotes"
    if not isinstance(s["transcripts_dir"], str) or not s["transcripts_dir"].strip():
        return "transcripts_dir: must be a folder name or path in quotes"
    return None


def load_settings(preferences=None, use_preferences=True):
    """Core defaults, then the lecture_videos: block of preferences.md: (settings, source)."""
    settings, source = dict(CORE_SETTINGS), "core defaults"
    path = None
    if use_preferences:
        path = Path(preferences) if preferences else find_preferences()
    if not path:
        return settings, source
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as e:
        sys.exit(f"cannot read {path}: {e}")
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    try:
        front = (yaml.safe_load(m.group(1)) or {}) if m else {}
    except yaml.YAMLError as e:
        sys.exit(f"cannot read the settings in {path}: {e}")
    block = front.get("lecture_videos") or {}
    if not isinstance(block, dict):
        sys.exit(f"lecture_videos: in {path} must be a block of settings.")
    for key, value in block.items():
        if key not in settings:
            note(f"unknown setting lecture_videos.{key} in {path.name}")
            continue
        settings[key] = value
    problem = settings_problem(settings)
    if problem:
        sys.exit(f"lecture_videos.{problem} (in {path})")
    return settings, str(path)


def kinds_for(settings, language, course=None):
    """The words for {kind}: the preferences' (or the core's) for the language, plus the
    course file's own."""
    kinds = settings.get("kinds")
    if isinstance(kinds, dict):
        kinds = kinds.get(language)
    words = list(kinds) if kinds else list(KINDS.get(language, KINDS["en"]))
    extra = (course or {}).get("kinds")
    if isinstance(extra, list):
        words += [w for w in extra if isinstance(w, str) and w not in words]
    return words


# ---------------------------------------------------------------------------
# The course file

def course_path(value=None):
    return Path(value) if value else Path.cwd() / COURSE_FILE


def load_course(path, required=True):
    if not path.is_file():
        if required:
            sys.exit(f"No course file at {path}. Create it first (the skill's "
                     f"reference/course-file.md), or pass --course-file.")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read the course file {path}: {e}")
    if not isinstance(data, dict):
        sys.exit(f"{path}: the course file must be a JSON object.")
    return data


def save_course(path, data):
    """Write the course file in one step, waiting briefly if a sync client holds it."""
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(prefix=".lecture-videos-", suffix=".tmp", dir=str(path.parent))
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    for _ in range(20):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.5)
    raise OSError(f"cannot write {path} (locked by Dropbox or an editor?). "
                  f"The new content is in {tmp}: copy it over {path.name} by hand.")


def resolve(base, value):
    path = Path(str(value)).expanduser()
    return path if path.is_absolute() else base / path


def same_path(a, b):
    return os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))


def stem_of(video):
    return Path(str(video.get("recording") or "")).stem


def course_videos(data):
    videos = data.get("videos") if data else None
    return [v for v in videos if isinstance(v, dict)] if isinstance(videos, list) else []


def fingerprint(v):
    """What the teacher approves: the texts, the kind, the files and the privacy."""
    keys = ("recording", "kind", "title", "description", "slides", "page", "privacy", "tags")
    blob = json.dumps({k: v.get(k) for k in keys}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]


def is_approved(v):
    return bool(v.get("approved")) and v.get("approved") == fingerprint(v)


# ---------------------------------------------------------------------------
# Recordings: times, lengths, transcripts

def stamp_of(name):
    m = STAMP.search(Path(name).stem)
    if not m:
        return None
    try:
        return dt.datetime(*map(int, m.groups()))
    except ValueError:
        return None


def parse_recorded(value):
    try:
        return dt.datetime.fromisoformat(str(value))
    except ValueError:
        return None


def day_facts(when, language):
    names = WEEKDAYS.get(language, WEEKDAYS["en"])
    return {"date": when.date().isoformat(), "weekday": names[when.weekday()],
            "day": f"{when.day}/{when.month}", "week": when.isocalendar()[1],
            "start": when.strftime("%H:%M")}


def probe_duration(path):
    """The length in seconds (ffprobe), or None."""
    exe = shutil.which("ffprobe")
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "-v", "error", "-show_entries", "format=duration",
                              "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=120)
        return float(out.stdout.strip().splitlines()[0])
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


def clock(seconds):
    s = int(round(seconds))
    h, rest = divmod(s, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def size_text(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def transcript_index(roots):
    """Recording stem -> its <stem>.transcript.md, searched in the folders given (recursively)."""
    found = {}
    for root in roots:
        if root and Path(root).is_dir():
            for path in Path(root).rglob("*.transcript.md"):
                found.setdefault(path.name[:-len(".transcript.md")], path)
    return found


def transcript_roots(settings, cpath):
    """Where transcripts are looked for: the course's transcripts folder first, then the
    recordings folder, then the whole course folder."""
    roots = [resolve(cpath.parent, settings["transcripts_dir"])]
    if settings["recordings_dir"]:
        roots.append(Path(settings["recordings_dir"]).expanduser())
    roots.append(cpath.parent)
    return roots


# ---------------------------------------------------------------------------
# Checking the course file

def chapters_of(description):
    """[(seconds, stamp, name)] for the chapter lines of a description."""
    chapters = []
    for line in description.splitlines():
        m = CHAPTER_LINE.match(line)
        if m:
            seconds = 0
            for part in m.group(1).split(":"):
                seconds = seconds * 60 + int(part)
            chapters.append((seconds, m.group(1), m.group(2).strip()))
    return chapters


def title_regex(pattern, course):
    regex = re.escape(pattern)
    regex = regex.replace(re.escape("{course}"), re.escape(course))
    regex = regex.replace(re.escape("{year}"), r"(?P<year>\d{4})")
    regex = regex.replace(re.escape("{kind}"), "(?P<kind>.+?)")
    regex = regex.replace(re.escape("{topic}"), "(?P<topic>.+)")
    return re.compile(regex + r"\Z")


def check_recording(v, where, base, files, seen, add):
    """Checks the recording and its time; returns its length in seconds when known."""
    recording = v.get("recording")
    if not isinstance(recording, str) or not recording.strip():
        add("ERROR", where, "recording: the recording's file is missing")
        return None
    stem = Path(recording).stem
    if stem in seen:
        add("ERROR", where, f"the recording is listed twice (also {seen[stem]})")
    seen[stem] = where
    recorded = parse_recorded(v.get("recorded"))
    if not recorded:
        add("ERROR", where, f"recorded: {v.get('recorded')!r} is not a date and time like "
                            f"2026-09-08T10:15:02")
    else:
        stamp = stamp_of(recording)
        if stamp and stamp != recorded:
            add("WARN", where, f"recorded: {recorded:%Y-%m-%d %H:%M:%S} differs from the file "
                               f"name's {stamp:%Y-%m-%d %H:%M:%S}")
    if v.get("status") == "planned" and files:
        path = resolve(base, recording)
        if not path.is_file():
            add("ERROR", where, f"recording not found: {path}")
            return None
        return probe_duration(path)
    return None


def check_title(v, where, settings, course, kinds, seen, add):
    title = v.get("title")
    if not isinstance(title, str) or not title.strip():
        add("ERROR", where, "title is missing")
        return
    if len(title) > TITLE_MAX:
        add("ERROR", where, f"title has {len(title)} characters; YouTube allows {TITLE_MAX}")
    if "<" in title or ">" in title:
        add("ERROR", where, "title contains < or >, which YouTube does not allow")
    if title != title.strip() or "  " in title:
        add("WARN", where, "title has extra spaces")
    if title in seen:
        add("ERROR", where, f"the same title as {seen[title]}: students cannot tell them apart")
    seen[title] = where
    pattern = settings["title"]
    recorded = parse_recorded(v.get("recorded"))
    m = title_regex(pattern, course).match(title)
    if not m:
        year = f" and year {recorded.year}" if "{year}" in pattern and recorded else ""
        add("WARN", where, f"title does not follow the pattern \"{pattern}\" with course "
                           f"\"{course}\"{year}")
        return
    year = m.groupdict().get("year")
    if year is not None and recorded and int(year) != recorded.year:
        add("WARN", where, f"the title says {year}, but the recording is from {recorded.year}")
    kind = m.groupdict().get("kind")
    if kind is not None and kind not in kinds:
        add("WARN", where, f"kind \"{kind}\" is not one of: {', '.join(kinds)}")
    if kind is not None and v.get("kind") and v["kind"] != kind:
        add("WARN", where, f"kind is \"{v['kind']}\", but the title says \"{kind}\"")


def check_description(v, where, settings, duration, add):
    text = v.get("description")
    if not isinstance(text, str) or not text.strip():
        add("ERROR" if v.get("status") == "planned" else "WARN", where, "description is missing")
        return
    size = len(text.encode("utf-8"))
    if size > DESCRIPTION_MAX_BYTES:
        add("ERROR", where, f"description is {size} bytes; YouTube allows {DESCRIPTION_MAX_BYTES}")
    if "<" in text or ">" in text:
        add("ERROR", where, "description contains < or >, which YouTube does not allow")
    if re.search(r"https?://|www\.", text):
        add("WARN", where, "description contains a link; slides and material belong on Canvas")
    summary = text.replace("\r\n", "\n").strip().split("\n\n")[0]
    if len(summary) > SUMMARY_MAX:
        add("WARN", where, f"the summary is {len(summary)} characters; keep it under {SUMMARY_MAX} "
                           f"(1-3 sentences)")
    chapters = chapters_of(text)
    if not chapters:
        if settings["chapters"]:
            add("WARN", where, "description has no chapters (preferences: chapters: true)")
        return
    if chapters[0][0] != 0:
        add("ERROR", where, f"the first chapter must start at 00:00, not {chapters[0][1]}")
    if len(chapters) < 3:
        add("ERROR", where, f"{len(chapters)} chapter(s); YouTube needs at least 3")
    for (a, sa, _), (b, sb, _) in zip(chapters, chapters[1:]):
        if b <= a:
            add("ERROR", where, f"chapter times must increase ({sa} then {sb})")
        elif b - a < 10:
            add("ERROR", where, f"chapter {sa} is shorter than 10 s, YouTube's minimum")
        elif b - a < 60:
            add("WARN", where, f"chapter {sa} is shorter than a minute")
    for seconds, stamp, _ in chapters:
        parts = [int(p) for p in stamp.split(":")]
        if parts[-1] >= 60 or (len(parts) == 3 and parts[1] >= 60):
            add("ERROR", where, f"{stamp} is not a valid time")
        elif len(parts) == 2 and parts[0] >= 60:
            add("WARN", where, f"write {clock(seconds)} rather than {stamp}")
        if duration and seconds >= duration:
            add("ERROR", where, f"chapter {stamp} is after the end of the recording "
                                f"({clock(duration)})")
    last = chapters[-1]
    if duration and 0 < duration - last[0] < 10:
        add("ERROR", where, f"the last chapter, {last[1]}, is shorter than 10 s, YouTube's minimum")


def check_files(v, where, base, files, add):
    page = v.get("page")
    if page:
        if not str(page).lower().endswith(".qmd"):
            add("WARN", where, f"page: {page} is not a .qmd page")
        elif files and not resolve(base, page).is_file():
            add("ERROR", where, f"page not found: {page}")
    slides = v.get("slides", [])
    if not isinstance(slides, list):
        add("ERROR", where, "slides must be a list of files")
        return
    for item in slides:
        if not str(item).lower().endswith(".pdf"):
            add("WARN", where, f"slides: {item} is not a PDF; the Canvas page links PDFs")
        if files and not resolve(base, item).is_file():
            add("ERROR", where, f"slides not found: {item}")


def check_course(data, path, settings, files=True):
    """The course file's problems as (level, where, message); level is ERROR or WARN."""
    issues = []

    def add(level, where, message):
        issues.append((level, where, message))

    base = path.parent
    if data.get("schema") != SCHEMA:
        add("ERROR", "course file", f"schema must be \"{SCHEMA}\"")
    course = data.get("course")
    if not isinstance(course, str) or not course.strip():
        add("ERROR", "course file", "course: the course name used in the titles is missing")
        course = ""
    language = data.get("language")
    if not isinstance(language, str) or not LANGUAGE.fullmatch(language):
        add("ERROR", "course file", "language: a language code such as \"sv\" or \"en\" is missing")
        language = "en"
    playlist = data.get("playlist")
    if not playlist:
        add("WARN", "course file", "playlist: none yet (youtube.py playlists, or playlist-create)")
    elif not isinstance(playlist, str) or not PLAYLIST_ID.fullmatch(playlist):
        add("ERROR", "course file", f"playlist: {playlist!r} does not look like a playlist id")
    for key in ("canvas_dir", "slides_dir"):
        value = data.get(key)
        if not value:
            add("WARN", "course file", f"{key}: not set")
        elif files and not resolve(base, value).is_dir():
            add("WARN", "course file", f"{key}: no folder {value}")
    if data.get("kinds") is not None and word_lists_problem(data["kinds"]):
        add("ERROR", "course file", "kinds: must be a list of words, e.g. [\"Laboration\"]")
    videos = data.get("videos", [])
    if not isinstance(videos, list):
        add("ERROR", "course file", "videos must be a list")
        return issues
    kinds = kinds_for(settings, language, data)
    recordings, titles = {}, {}
    for i, v in enumerate(videos, 1):
        if not isinstance(v, dict):
            add("ERROR", f"videos[{i}]", "each video must be a JSON object")
            continue
        where = stem_of(v) or f"videos[{i}]"
        if v.get("status") not in STATUSES:
            add("ERROR", where, f"status: {v.get('status')!r} is not one of {', '.join(STATUSES)}")
        duration = check_recording(v, where, base, files, recordings, add)
        if v.get("status") == "skipped":  # not going anywhere: only the recording matters
            continue
        if v.get("privacy") is not None and v["privacy"] not in PRIVACY:
            add("ERROR", where, f"privacy: {v['privacy']!r} is not one of {', '.join(PRIVACY)}")
        check_title(v, where, settings, course, kinds, titles, add)
        check_description(v, where, settings, duration, add)
        if v.get("status") == "uploaded":
            video_id = v.get("video_id")
            if not isinstance(video_id, str) or not VIDEO_ID.fullmatch(video_id):
                add("ERROR", where, f"video_id: {video_id!r} is not a YouTube video id")
            elif video_id not in str(v.get("url") or ""):
                add("WARN", where, "url does not contain the video_id")
        check_files(v, where, base, files, add)
    return issues


def print_issues(issues, label):
    for level, where, message in issues:
        print(f"{level:<5}  {where}: {message}")
    errors = sum(1 for level, _, _ in issues if level == "ERROR")
    print(f"{label}: {errors} error(s), {len(issues) - errors} warning(s)")
    return errors


# ---------------------------------------------------------------------------
# The review: the page, and the text it copies

def review_entry(v, cpath, course, transcripts, files):
    language = course.get("language") or "en"
    base = cpath.parent
    recorded = parse_recorded(v.get("recorded")) or stamp_of(v["recording"])
    recording = resolve(base, v["recording"])
    duration = probe_duration(recording) if files and recording.is_file() else None
    facts = day_facts(recorded, language) if recorded else None
    when = []
    if facts:
        when = [f"{facts['weekday']} {facts['day']} {recorded.year}",
                f"{WEEK_WORD.get(language, 'Week').lower()} {facts['week']}",
                f"start {facts['start']}"]
    if duration:
        when.append(clock(duration))
    row = (f"{WEEK_WORD.get(language, 'Week')} {facts['week']} · "
           f"{facts['weekday'].capitalize()} {facts['day']}") if facts else ""
    links = []
    transcript = transcripts.get(stem_of(v))
    if transcript:
        links.append(["Transkript", transcript.resolve().as_uri()])
    links.append(["Inspelning", recording.resolve().as_uri()])
    slides = v.get("slides") or []
    return {"stem": stem_of(v), "kind": v.get("kind", ""), "title": v.get("title", ""),
            "description": v.get("description", ""), "slides": slides,
            "slide_links": [[Path(s).name, resolve(base, s).resolve().as_uri()] for s in slides],
            "page": v.get("page", ""), "row": row, "when": " · ".join(when), "links": links}


def write_review_page(out, title, course, entries):
    template = (Path(__file__).resolve().parent / "review-page.html").read_text(encoding="utf-8")
    key = hashlib.sha256(json.dumps([title, entries], ensure_ascii=False).encode("utf-8")) \
        .hexdigest()[:12]
    data = {"title": title, "course": course, "key": key, "videos": entries}
    payload = json.dumps(data, ensure_ascii=True).replace("</", "<\\/")
    out.write_text(template.replace("__DATA__", payload).replace("__TITLE__", html.escape(title)),
                   encoding="utf-8")


def read_block(lines, i):
    """The lines between a pair of lines that are just \"\"\", starting at lines[i]."""
    block, i = [], i + 1
    while i < len(lines) and lines[i].strip() != '"""':
        block.append(lines[i])
        i += 1
    return "\n".join(block), i + 1


def parse_review(text):
    """The review text from the page: ({stem: {choice, titel, beskrivning, bilder, kommentar}},
    the general comment or None)."""
    lines = text.replace("\r\n", "\n").split("\n")
    reviews, other, current, i = {}, None, None, 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        m = REVIEW_HEAD.match(line)
        if m:
            current = reviews.setdefault(m.group(1).strip(), {})
            current["choice"] = REVIEW_CHOICE[m.group(2).lower()]
            continue
        if REVIEW_OTHER.match(line):
            current = other = {}
            continue
        m = REVIEW_FIELD.match(line)
        if m and current is not None:
            name, rest = m.group(1).lower(), m.group(2)
            if not rest.strip() and i < len(lines) and lines[i].strip() == '"""':
                value, i = read_block(lines, i)
            else:
                value = rest.strip()
            current[name] = value
    return reviews, (other or {}).get("kommentar")


def short(text, n=70):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[:n - 1] + "…"


def apply_review(data, reviews):
    """Applies the review to the course file's videos; returns the report lines and the stems
    whose entries changed. Raises ValueError (nothing changed) if the review names a video that
    is not planned."""
    by_stem = {stem_of(v): v for v in course_videos(data)}
    problems = [f"{s}: not in the course file" for s in reviews if s not in by_stem]
    problems += [f"{s}: its status is {by_stem[s].get('status')}, not planned" for s in reviews
                 if s in by_stem and by_stem[s].get("status") != "planned"]
    if problems:
        raise ValueError("; ".join(problems))
    report, touched = [], []
    for stem, r in reviews.items():
        v, said = by_stem[stem], []
        if "titel" in r and r["titel"] != v.get("title"):
            said.append(f"title \"{short(v.get('title'))}\" -> \"{short(r['titel'])}\"")
            v["title"] = r["titel"]
        if "beskrivning" in r and r["beskrivning"].strip() != (v.get("description") or "").strip():
            said.append("description edited by the teacher")
            v["description"] = r["beskrivning"].strip()
        if "bilder" in r:
            slides = [s.strip() for s in r["bilder"].split(";") if s.strip()]
            if slides != (v.get("slides") or []):
                said.append(f"slides {v.get('slides') or []} -> {slides}")
                v["slides"] = slides
        if r["choice"] == "skip":
            v["status"] = "skipped"
            v.pop("approved", None)
            state = "not now (status skipped)"
        elif r["choice"] == "approve":
            v["approved"] = fingerprint(v)
            state = "approved"
        else:
            v.pop("approved", None)
            state = "to revise, then show again"
        line = f"{stem}: {state}"
        if said:
            line += "; " + "; ".join(said)
        if r.get("kommentar"):
            line += f"; comment: \"{' '.join(r['kommentar'].split())}\""
        report.append(line)
        touched.append(stem)
    return report, touched


# ---------------------------------------------------------------------------
# Canvas pages

def safe_name(name):
    """A link-safe file name: '3. Kontakt och värme.pdf' -> '3_kontakt_och_värme.pdf'."""
    stem, suffix = os.path.splitext(name)
    stem = re.sub(r"^(\d+)\.\s*", r"\1_", stem.strip())
    stem = re.sub(r"[^\w.-]+", "_", stem)
    stem = re.sub(r"_{2,}", "_", stem).strip("_.")
    return ((stem or "slides") + suffix).lower()


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def canvas_root(page, course, cpath, explicit=None):
    if explicit:
        return Path(explicit)
    if course and course.get("canvas_dir"):
        return resolve(cpath.parent, course["canvas_dir"])
    for parent in page.resolve().parents:
        if (parent / "config.toml").is_file():
            return parent
    sys.exit("Cannot find the CQS course folder (config.toml) above the page; pass --canvas-dir.")


def weekday_of(word):
    """(weekday index, language) for a weekday name or its first three or more letters."""
    w = word.lower()
    if len(w) < 3:
        return None
    for language, names in WEEKDAYS.items():
        for index, name in enumerate(names):
            if name.startswith(w):
                return index, language
    return None


def nearest_date(day, month, reference):
    best = None
    for year in (reference.year - 1, reference.year, reference.year + 1):
        try:
            d = dt.date(year, month, day)
        except ValueError:
            continue
        if best is None or abs((d - reference).days) < abs((best - reference).days):
            best = d
    return best


def reference_date(page, course, cpath):
    """The day the page's d/m dates are read near: the recordings linked from it, else today."""
    videos = course_videos(course)
    dates = [parse_recorded(v.get("recorded")) for v in videos
             if v.get("page") and same_path(resolve(cpath.parent, v["page"]), page)]
    dates = [d for d in dates if d] or [d for d in (parse_recorded(v.get("recorded"))
                                                    for v in videos) if d]
    if not dates:
        return dt.date.today()
    return dt.date.fromordinal(int(statistics.median(d.toordinal() for d in dates)))


def unfenced(text):
    """The text with fenced code blocks blanked out, line numbers kept."""
    lines, fence = [], False
    for line in text.split("\n"):
        if line.strip().startswith("```"):
            fence = not fence
            lines.append("")
            continue
        lines.append("" if fence else line)
    return "\n".join(lines)


def check_page(page, course, cpath, files=True):
    issues = []

    def add(level, where, message):
        issues.append((level, where, message))

    text = unfenced(page.read_text(encoding="utf-8-sig").replace("\r\n", "\n"))
    reference = reference_date(page, course, cpath)
    week, days = None, {}
    for n, line in enumerate(text.split("\n"), 1):
        row = line.strip()
        if not row.startswith("|"):
            continue
        first = row.strip("|").split("|")[0].strip()
        m = WEEK_LABEL.match(first)
        if m:
            week = (int(m.group(1)), n)
            continue
        m = DAY_LABEL.match(first)
        found = weekday_of(m.group(1)) if m else None
        if not found:
            continue
        index, language = found
        day, month = int(m.group(2)), int(m.group(3))
        where = f"line {n}"
        date = nearest_date(day, month, reference)
        if not date:
            add("ERROR", where, f"\"{first}\": {day}/{month} is not a date")
            continue
        if date.weekday() != index:
            add("ERROR", where, f"\"{first}\": {day}/{month} {date.year} is a "
                                f"{WEEKDAYS[language][date.weekday()]}")
        if week and date.isocalendar()[1] != week[0]:
            add("ERROR", where, f"\"{first}\": {day}/{month} {date.year} is in week "
                                f"{date.isocalendar()[1]}, but the row is under week {week[0]} "
                                f"(line {week[1]})")
        if date in days:
            add("WARN", where, f"\"{first}\": the same day as line {days[date]}")
        days[date] = n
    for m in MD_LINK.finditer(text):
        target = m.group(1).strip("<>")
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
            continue
        target = unquote(target.split("#")[0])
        if files and target and not (page.parent / target).exists():
            n = text.count("\n", 0, m.start()) + 1
            add("ERROR", f"line {n}", f"link target not found: {target}")
    linked = set(YOUTUBE_LINK.findall(text))
    for v in course_videos(course):
        if v.get("status") == "uploaded" and v.get("page") and v.get("video_id") not in linked \
                and same_path(resolve(cpath.parent, v["page"]), page):
            add("WARN", stem_of(v), f"uploaded ({v.get('url')}) but not linked on this page yet")
    return issues


# ---------------------------------------------------------------------------
# Commands

def cmd_recordings(args):
    settings, _ = load_settings(args.preferences, not args.no_preferences)
    folder = args.dir or settings["recordings_dir"]
    if not folder:
        sys.exit("No recordings folder: set lecture_videos.recordings_dir in your preferences.md "
                 "(in OBS: Settings > Output > Recording Path), or pass --dir.")
    folder = Path(folder).expanduser()
    if not folder.is_dir():
        sys.exit(f"The recordings folder does not exist: {folder}")
    cpath = course_path(args.course_file)
    course = load_course(cpath, required=False) or {}
    language = course.get("language") or "en"
    if args.all:
        since = None
    elif args.since:
        since = dt.date.fromisoformat(args.since)
    else:
        since = dt.date.today() - dt.timedelta(days=args.days)
    status = {stem_of(v): v.get("status") for v in course_videos(course)}
    transcripts = transcript_index(transcript_roots(dict(settings, recordings_dir=str(folder)),
                                                    cpath))
    rows = []
    for path in sorted(folder.iterdir()):
        if not path.is_file() or path.suffix.lower() not in VIDEO_SUFFIXES:
            continue
        stamp = stamp_of(path.name)
        when = stamp or dt.datetime.fromtimestamp(path.stat().st_mtime)
        if since and when.date() < since:
            continue
        transcript = transcripts.get(path.stem)
        duration = probe_duration(path)
        rows.append({"recording": str(path), "recorded": when.isoformat(timespec="seconds"),
                     "time_from": "file name" if stamp else "file date", **day_facts(when, language),
                     "duration_s": round(duration) if duration else None,
                     "size": path.stat().st_size,
                     "transcript": str(transcript) if transcript else None,
                     "status": status.get(path.stem)})
    rows.sort(key=lambda r: r["recorded"])
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    span = "all dates" if since is None else f"since {since.isoformat()}"
    course_note = cpath.name if course else "no course file"
    print(f"Recordings in {folder} ({span}; {course_note})")
    print(f"New transcripts go to: {resolve(cpath.parent, settings['transcripts_dir'])}")
    if not rows:
        print("  none")
        return 0
    print(f"  {'recording':<26} {'day':<14} {'week':>4}  {'start':<5}  {'length':>7}  "
          f"{'size':>8}  {'status':<8}  transcript")
    for r in rows:
        name = Path(r["recording"]).name
        transcript = r["transcript"] or "-"
        if r["transcript"]:
            try:
                transcript = Path(r["transcript"]).resolve().relative_to(
                    cpath.parent.resolve()).as_posix()
            except ValueError:
                pass
        approx = "" if r["time_from"] == "file name" else " (file date)"
        length = clock(r["duration_s"]) if r["duration_s"] else "?"
        print(f"  {name:<26} {r['weekday'] + ' ' + r['day']:<14} {r['week']:>4}  {r['start']:<5}  "
              f"{length:>7}  {size_text(r['size']):>8}  {r['status'] or '-':<8}  "
              f"{transcript}{approx}")
    return 0


def cmd_check(args):
    settings, source = load_settings(args.preferences, not args.no_preferences)
    path = course_path(args.course_file)
    data = load_course(path)
    print(f"Settings: {source}")
    issues = check_course(data, path, settings, files=not args.no_files)
    return 1 if print_issues(issues, path.name) else 0


def cmd_review_page(args):
    settings, _ = load_settings(args.preferences, not args.no_preferences)
    cpath = course_path(args.course_file)
    data = load_course(cpath)
    todo = [v for v in course_videos(data) if v.get("status") == "planned"
            and (args.all or not is_approved(v))]
    if args.only:
        todo = [v for v in todo if stem_of(v) in set(args.only)]
        missing = sorted(set(args.only) - {stem_of(v) for v in todo})
        if missing:
            sys.exit(f"Not planned and waiting for review: {', '.join(missing)}")
    if not todo:
        print("Nothing to review: no planned video waits for the teacher's approval.")
        return 0
    stems = {stem_of(v) for v in todo}
    issues = [i for i in check_course(data, cpath, settings, files=not args.no_files)
              if i[1] in stems | {"course file"}]
    if any(level == "ERROR" for level, _, _ in issues):
        print_issues(issues, cpath.name)
        print("Fix the errors before showing the drafts to the teacher.")
        return 1
    transcripts = transcript_index(transcript_roots(settings, cpath))
    todo.sort(key=lambda v: str(v.get("recorded", "")))
    entries = [review_entry(v, cpath, data, transcripts, not args.no_files) for v in todo]
    title = f"Granskning: videor i {data.get('course', '')}"
    out = Path(args.out) if args.out else cpath.parent / REVIEW_PAGE
    write_review_page(out, title, data.get("course", ""), entries)
    print(f"wrote {out} ({len(entries)} video(s) to review)")
    if args.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


def cmd_apply(args):
    settings, _ = load_settings(args.preferences, not args.no_preferences)
    cpath = course_path(args.course_file)
    data = load_course(cpath)
    if args.review == "-":
        text = sys.stdin.read()
    else:
        text = Path(args.review).read_text(encoding="utf-8-sig")
    reviews, other = parse_review(text)
    if not reviews and not other:
        sys.exit("No review in the text: expected lines like '### 2026-09-08 10-15-02 · Godkänn'.")
    try:
        report, touched = apply_review(data, reviews)
    except ValueError as e:
        sys.exit(f"Nothing applied: {e}")
    save_course(cpath, data)
    for line in report:
        print(line)
    if other:
        print(f"Other comment: \"{' '.join(other.split())}\"")
    counts = {}
    for v in course_videos(data):
        if stem_of(v) in touched:
            state = v["status"] if v["status"] != "planned" else \
                ("approved" if is_approved(v) else "to revise")
            counts[state] = counts.get(state, 0) + 1
    print(f"Saved {cpath.name}: " + ", ".join(f"{n} {s}" for s, n in sorted(counts.items())))
    issues = [i for i in check_course(data, cpath, settings) if i[1] in set(touched)]
    if issues:
        print_issues(issues, "after the review")
    return 1 if any(level == "ERROR" for level, _, _ in issues) else 0


def cmd_approve(args):
    if not args.only and not args.all:
        sys.exit("Name the videos the teacher approved (--only STEM ...), or --all.")
    cpath = course_path(args.course_file)
    data = load_course(cpath)
    todo = [v for v in course_videos(data) if v.get("status") in ("planned", "uploaded")
            and (stem_of(v) in set(args.only or []) or args.all and v.get("status") == "planned")]
    missing = sorted(set(args.only or []) - {stem_of(v) for v in todo})
    if missing:
        sys.exit(f"Not planned or uploaded in the course file: {', '.join(missing)}")
    for v in todo:
        v["approved"] = fingerprint(v)
        print(f"{stem_of(v)}: approved")
    save_course(cpath, data)
    return 0


def cmd_pdf(args):
    source = Path(args.slides)
    if not source.is_file():
        sys.exit(f"No such file: {source}")
    if source.suffix.lower() != ".pdf":
        sys.exit(f"{source.name} is not a PDF. Export the slides to PDF first, then run this again.")
    page = Path(args.page)
    if not page.is_file():
        sys.exit(f"No such page: {page}")
    cpath = course_path(args.course_file)
    course = load_course(cpath, required=False)
    files_dir = canvas_root(page, course, cpath, args.canvas_dir) / "files"
    name = safe_name(source.name)
    existing = {p.name.lower(): p for p in files_dir.iterdir()} if files_dir.is_dir() else {}
    target = existing.get(name, files_dir / name)
    if target.exists():
        if target.stat().st_size == source.stat().st_size and digest(target) == digest(source):
            state = "already there"
        elif args.replace:
            shutil.copy2(source, target)
            state = "replaced"
        else:
            print(f"ERROR  {target} exists with other content (updated slides?). Ask the teacher, "
                  f"then run again with --replace to overwrite it.")
            return 1
    else:
        files_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        state = "copied"
    link = Path(os.path.relpath(target.resolve(), page.resolve().parent)).as_posix()
    print(f"{state}: {target}")
    print(f"link: {link}")
    print(f"name: {source.name}")
    return 0


def cmd_check_page(args):
    cpath = course_path(args.course_file)
    course = load_course(cpath, required=False)
    errors = 0
    for value in args.pages:
        page = Path(value)
        if not page.is_file():
            print(f"ERROR  {value}: no such page")
            errors += 1
            continue
        errors += print_issues(check_page(page, course, cpath, files=not args.no_files), page.name)
    return 1 if errors else 0


def cmd_status(args):
    cpath = course_path(args.course_file)
    videos = sorted(course_videos(load_course(cpath)), key=lambda v: str(v.get("recorded", "")))
    pages, counts = {}, {}
    for v in videos:
        state = v.get("status", "?")
        if state == "planned":
            state = "approved" if is_approved(v) else "draft"
        counts[state] = counts.get(state, 0) + 1
        link = "-"
        if state == "uploaded":
            link = "no page"
            if v.get("page"):
                page = resolve(cpath.parent, v["page"])
                if page not in pages:
                    pages[page] = set(YOUTUBE_LINK.findall(page.read_text(encoding="utf-8-sig"))) \
                        if page.is_file() else None
                if pages[page] is None:
                    link = "page missing"
                else:
                    link = "linked" if v.get("video_id") in pages[page] else "NOT LINKED"
            if link != "linked":
                counts["not linked"] = counts.get("not linked", 0) + 1
        print(f"  {stem_of(v):<22} {state:<9} {link:<12} {v.get('url') or '':<44} {v.get('title', '')}")
    order = ("draft", "approved", "uploaded", "not linked", "skipped")
    print(f"{cpath.name}: " + ", ".join(f"{counts.get(k, 0)} {k}" for k in order))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name, func, help_text, preferences=False):
        p = sub.add_parser(name, help=help_text, description=help_text)
        p.add_argument("--course-file", help=f"the course file (default: ./{COURSE_FILE})")
        if preferences:
            p.add_argument("--preferences", help="this preferences.md instead of the teacher's")
            p.add_argument("--no-preferences", action="store_true", help="use the core defaults")
        p.set_defaults(func=func)
        return p

    p = command("recordings", cmd_recordings, "list the recordings and their state", True)
    p.add_argument("--dir", help="the recordings folder (default: preferences recordings_dir)")
    p.add_argument("--since", help="only recordings from this date (YYYY-MM-DD)")
    p.add_argument("--days", type=int, default=14, help="only the last N days (default 14)")
    p.add_argument("--all", action="store_true", help="every recording in the folder")
    p.add_argument("--json", action="store_true", help="machine-readable output")

    p = command("check", cmd_check, "validate the course file", True)
    p.add_argument("--no-files", action="store_true", help="skip the checks that need the files")

    p = command("review-page", cmd_review_page, "write the review page for the teacher", True)
    p.add_argument("--only", nargs="+", metavar="STEM", help="only these recordings")
    p.add_argument("--all", action="store_true", help="also planned videos already approved")
    p.add_argument("--out", help=f"the page (default: {REVIEW_PAGE} next to the course file)")
    p.add_argument("--open", action="store_true", help="open it in the browser")
    p.add_argument("--no-files", action="store_true", help="skip the checks that need the files")

    p = command("apply", cmd_apply, "apply the review copied from the page", True)
    p.add_argument("review", help="a file with the copied text, or - for stdin")

    p = command("approve", cmd_approve, "approve videos the teacher approved in the chat")
    p.add_argument("--only", nargs="+", metavar="STEM", help="the approved recordings")
    p.add_argument("--all", action="store_true", help="every planned video")

    p = command("pdf", cmd_pdf, "copy slides into the Canvas files folder and print the link")
    p.add_argument("slides", help="the slide PDF")
    p.add_argument("--page", required=True, help="the Canvas page that will link it")
    p.add_argument("--canvas-dir", help="the CQS course folder (default: from the course file)")
    p.add_argument("--replace", action="store_true", help="overwrite a different file of that name")

    p = command("check-page", cmd_check_page, "check a Canvas video page")
    p.add_argument("pages", nargs="+", help="the .qmd page(s)")
    p.add_argument("--no-files", action="store_true", help="skip the link-target checks")

    command("status", cmd_status, "planned, uploaded and linked videos")
    return parser


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
