#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow>=10", "yt-dlp>=2024.1"]
# ///
"""The helpers of the screencast-chapter skill: the recording, its frames, the figures, checks.

    python screencast.py covered ROOT SOURCE
    python screencast.py fetch SOURCE --out DIR [--max-height 1440] [--every 10]
    python screencast.py frame DIR TIME [TIME ...]
    python screencast.py composite SPEC.json --video DIR --out FOLDER [NAME ...]
    python screencast.py check QMD [--video DIR] [--spec SPEC.json]

covered    lists the files under ROOT (.qmd, .md, .ipynb) that already link the video.
fetch      downloads a YouTube video (or copies a local file) to DIR/video.mp4, writes
           DIR/info.json (title, date, duration, id, size) and contact sheets
           DIR/sheets/sheetNN.png of one frame every --every seconds, each stamped with its time
           (to within a few seconds: the sheets are for finding moments, not for reading values).
frame      full-resolution frames at the given times (MM:SS or HH:MM:SS) to DIR/frames/, for
           reading numbers and finding crop boxes.
composite  builds the figures of SPEC.json: per figure, panels [time, [left, top, right, bottom]]
           cropped from full-resolution frames, scaled to one height and placed side by side.
check      the rules a script can check in a chapter: images exist, are referenced once, have a
           caption and are not too wide; the video is linked; no em dashes; a spec's times lie
           inside the video.

Needs ffmpeg and ffprobe on PATH. Exit code 1 on errors.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HEIGHT, GAP, MAX_WIDTH = 900, 16, 1800
YT_ID = re.compile(r'(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})')


def die(msg):
    print(f'error: {msg}', file=sys.stderr)
    sys.exit(1)


def need(tool):
    if not shutil.which(tool):
        die(f'{tool} is not on PATH (install ffmpeg, which includes ffprobe)')


def seconds(t):
    """'MM:SS', 'HH:MM:SS' or a number of seconds, as float seconds."""
    if isinstance(t, (int, float)):
        return float(t)
    parts = [float(p) for p in str(t).split(':')]
    s = 0.0
    for p in parts:
        s = 60 * s + p
    return s


def stamp(s):
    s = int(round(s))
    return f'{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60:02d}:{s % 60:02d}'


def video_id(source):
    m = YT_ID.search(source)
    return m.group(1) if m else None


# ---------------------------------------------------------------- covered

def cmd_covered(a):
    vid = video_id(a.source) or Path(a.source).stem
    hits = []
    for p in Path(a.root).rglob('*'):
        if p.suffix not in ('.qmd', '.md', '.ipynb') or any(
                part.startswith(('.', '_')) for part in p.relative_to(a.root).parts[:-1]):
            continue
        try:
            if vid in p.read_text(encoding='utf-8', errors='ignore'):
                hits.append(p)
        except OSError:
            pass
    for h in hits:
        print(h)
    print(json.dumps({'video': vid, 'covered': bool(hits), 'files': [str(h) for h in hits]}))


# ---------------------------------------------------------------- fetch

def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height:format=duration', '-of', 'json', str(path)],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    st = d['streams'][0]
    return st['width'], st['height'], float(d['format']['duration'])


def font(size):
    for name in ('DejaVuSans.ttf', 'arial.ttf', 'Arial.ttf', 'LiberationSans-Regular.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def contact_sheets(video, outdir, every, duration, cols=4, rows=5, width=480):
    tmp = outdir / 'thumbs'
    tmp.mkdir(parents=True, exist_ok=True)
    # keyframes only: ten times faster than decoding every frame; the stamps are then good to a
    # few seconds, and `frame` gives the exact frame
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-skip_frame', 'nokey', '-i', str(video), '-vf',
                    f'fps=1/{every},scale={width}:-2', str(tmp / 't%05d.png')], check=True)
    thumbs = sorted(tmp.glob('t*.png'))
    f = font(22)
    sheets = []
    per = cols * rows
    for k in range(0, len(thumbs), per):
        ims = [Image.open(t).convert('RGB') for t in thumbs[k:k + per]]
        w, h = ims[0].size
        sheet = Image.new('RGB', (cols * w, rows * h), 'white')
        for i, im in enumerate(ims):
            d = ImageDraw.Draw(im)
            # ffmpeg's fps filter takes the frame in the middle of each interval
            label = stamp((k + i) * every + every / 2)
            box = d.textbbox((0, 0), label, font=f)
            d.rectangle((0, 0, box[2] + 10, box[3] + 8), fill='black')
            d.text((5, 3), label, font=f, fill='yellow')
            sheet.paste(im, ((i % cols) * w, (i // cols) * h))
        p = outdir / f'sheet{k // per + 1:02d}.png'
        sheet.save(p)
        sheets.append(p)
    shutil.rmtree(tmp)
    return sheets


def cmd_fetch(a):
    need('ffmpeg'); need('ffprobe')
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    video = out / 'video.mp4'
    info = {'source': a.source}
    if Path(a.source).exists():
        if not video.exists():
            shutil.copy2(a.source, video)
        info.update(title=Path(a.source).stem, id=None, url=None, upload_date=None)
    else:
        import yt_dlp
        opts = {'quiet': True, 'no_warnings': True, 'outtmpl': str(out / 'video.%(ext)s'),
                'format': f'bv*[height<={a.max_height}]+ba/b[height<={a.max_height}]/b',
                'merge_output_format': 'mp4'}
        with yt_dlp.YoutubeDL(opts) as ydl:
            meta = ydl.extract_info(a.source, download=not video.exists())
        info.update(title=meta.get('title'), id=meta.get('id'), channel=meta.get('channel'),
                    url=f"https://www.youtube.com/watch?v={meta.get('id')}",
                    upload_date=meta.get('upload_date'), language=meta.get('language'))
    w, h, dur = probe(video)
    info.update(width=w, height=h, duration=round(dur, 1), duration_hms=stamp(dur),
                every=a.every)
    sheets = contact_sheets(video, out / 'sheets', a.every, dur)
    info['sheets'] = [str(s) for s in sheets]
    (out / 'info.json').write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(info, indent=2, ensure_ascii=False))


# ---------------------------------------------------------------- frame, composite

def grab(videodir, t):
    videodir = Path(videodir)
    p = videodir / 'frames' / f"F{stamp(seconds(t)).replace(':', '')}.png"
    if not p.exists():
        need('ffmpeg')
        p.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(seconds(t)), '-i',
                        str(videodir / 'video.mp4'), '-frames:v', '1', str(p)], check=True)
    return p


def cmd_frame(a):
    for t in a.times:
        p = grab(a.dir, t)
        print(p, Image.open(p).size)


def composite(videodir, panels):
    ims = []
    for t, box in panels:
        im = Image.open(grab(videodir, t)).convert('RGB')
        l, top, r, b = box
        if not (0 <= l < r <= im.width and 0 <= top < b <= im.height):
            die(f'crop box {box} at {t} lies outside the {im.width}x{im.height} frame')
        im = im.crop((l, top, r, b))
        s = HEIGHT / im.height
        ims.append(im.resize((round(im.width * s), HEIGHT), Image.LANCZOS))
    W = sum(i.width for i in ims) + GAP * (len(ims) - 1)
    out = Image.new('RGB', (W, HEIGHT), 'white')
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + GAP
    if W > MAX_WIDTH:
        out = out.resize((MAX_WIDTH, round(HEIGHT * MAX_WIDTH / W)), Image.LANCZOS)
    return out


def cmd_composite(a):
    spec = json.loads(Path(a.spec).read_text(encoding='utf-8'))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in a.names or spec:
        if name not in spec:
            die(f'{name} is not in {a.spec}')
        im = composite(a.video, spec[name])
        p = out / f'{name}.png'
        im.save(p, optimize=True)
        print(p, im.size)


# ---------------------------------------------------------------- check

IMG = re.compile(r'!\[(.*?)\]\(([^)\s]+)\)(\{[^}]*\})?', re.S)


def cmd_check(a):
    qmd = Path(a.qmd)
    text = qmd.read_text(encoding='utf-8')
    errors, warns = [], []
    seen = {}
    for cap, path, attrs in IMG.findall(text):
        if path.startswith('http'):
            continue
        seen[path] = seen.get(path, 0) + 1
        p = qmd.parent / path
        if not p.exists():
            errors.append(f'image missing: {path}')
            continue
        if not cap.strip():
            warns.append(f'image without a caption: {path}')
        if '#fig-' not in (attrs or ''):
            warns.append(f'image without a #fig- label, so it cannot be referenced: {path}')
        if p.suffix.lower() in ('.png', '.jpg', '.jpeg'):
            w, h = Image.open(p).size
            if w > MAX_WIDTH:
                warns.append(f'{path} is {w} px wide (at most {MAX_WIDTH})')
    for path, n in seen.items():
        if n > 1:
            warns.append(f'{path} is shown {n} times')
    for label in re.findall(r'#(fig-[\w-]+)', text):
        if f'@{label}' not in text:
            warns.append(f'@{label} is never referenced in the text')
    if '\u2014' in text:
        errors.append(f'{text.count(chr(0x2014))} em dash(es): use a comma, colon or parentheses')
    info = {}
    if a.video:
        ip = Path(a.video) / 'info.json'
        info = json.loads(ip.read_text(encoding='utf-8')) if ip.exists() else {}
        if info.get('id') and info['id'] not in text:
            errors.append(f"the video ({info['url']}) is not linked")
    if a.spec:
        spec = json.loads(Path(a.spec).read_text(encoding='utf-8'))
        dur = info.get('duration')
        for name, panels in spec.items():
            if not any(name in path for path in seen):
                warns.append(f'figure {name} of the spec is not used in the chapter')
            for t, _ in panels:
                if dur and seconds(t) > dur:
                    errors.append(f'{name}: time {t} is after the end of the video ({stamp(dur)})')
    for e in errors:
        print('ERROR', e)
    for w in warns:
        print('WARN ', w)
    print(f'{len(errors)} errors, {len(warns)} warnings, {len(seen)} images')
    sys.exit(1 if errors else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('covered'); p.add_argument('root'); p.add_argument('source')
    p.set_defaults(f=cmd_covered)
    p = sub.add_parser('fetch'); p.add_argument('source'); p.add_argument('--out', required=True)
    p.add_argument('--max-height', type=int, default=1440); p.add_argument('--every', type=int, default=10)
    p.set_defaults(f=cmd_fetch)
    p = sub.add_parser('frame'); p.add_argument('dir'); p.add_argument('times', nargs='+')
    p.set_defaults(f=cmd_frame)
    p = sub.add_parser('composite'); p.add_argument('spec'); p.add_argument('names', nargs='*')
    p.add_argument('--video', required=True); p.add_argument('--out', required=True)
    p.set_defaults(f=cmd_composite)
    p = sub.add_parser('check'); p.add_argument('qmd'); p.add_argument('--video'); p.add_argument('--spec')
    p.set_defaults(f=cmd_check)
    a = ap.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
