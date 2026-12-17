"""Private, key-free editing workflow shared by Flask and Telegram."""
import re
import subprocess
from pathlib import Path
from uuid import uuid4

from shorts_generator.config import LOCAL_OUTPUT_DIR
from shorts_generator.local.downloader import download_youtube_local
from shorts_generator.local.transcriber import _load_srt_cache, transcribe_local
from shorts_generator.url_validation import validate_youtube_url

ROOT = Path(LOCAL_OUTPUT_DIR) / "studio"
PLATFORMS = ("YouTube Shorts", "Instagram Reels", "TikTok")


def new_job():
    folder = ROOT / uuid4().hex
    folder.mkdir(parents=True)
    return folder


def select(segments, count, seconds):
    """Rank sentence windows by hooks, vocabulary and coverage, avoiding overlap."""
    candidates = []
    for i, first in enumerate(segments):
        start = first["start"]
        end = start
        words = []
        for j in range(i, len(segments)):
            line = segments[j]
            if line["start"] >= start + seconds or line["start"] > end + 5:
                break
            end = min(start + seconds, max(end, line["end"]))
            words.extend(line["text"].lower().split())
            if end >= start + seconds:
                break
        hook = bool(re.search(r"[?!0-9]|\b(nega|qanday|sir|why|how|как)\b", first["text"].lower()))
        score = 4 * hook + len(set(words)) + 12 * (end - start) / seconds
        candidates.append((score, start, end))
    chosen = []
    for _, start, end in sorted(candidates, key=lambda x: -x[0]):
        if end > start and all(end <= a or start >= b for a, b in chosen):
            chosen.append((start, end))
            if len(chosen) == count:
                break
    return chosen


def stamp(t):
    minutes, cs = divmod(round(t * 100), 6000)
    return f"{minutes//60}:{minutes%60:02}:{cs//100:02}.{cs%100:02}"


HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,48,&H00A0FFEC,&H00FFFFFF,&H00141210,&H90000000,-1,0,0,0,100,100,0,0,1,4,2,2,60,60,260,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def captions(lines, start, end):
    result = [HEADER]
    for line in lines:
        a, b = max(start, line["start"]), min(end, line["end"])
        if b <= a:
            continue
        words = re.sub(r"[{}\\]", "", line["text"]).split()
        for i in range(0, len(words), 4):
            step = (b - a) / len(words)
            left = stamp(a - start + i * step)
            right = stamp(min(b, a + (i + 4) * step) - start)
            effect = r"{\fad(70,70)\fscx88\fscy88\t(0,140,\fscx100\fscy100)}"
            result.append(f"Dialogue: 0,{left},{right},Default,,0,0,0,,{effect}{' '.join(words[i:i+4])}\n")
    return "".join(result)


def generate(folder, url="", language="uz", count=1, seconds=30,
             platform=PLATFORMS[0], subtitles=True):
    if platform not in PLATFORMS or language not in ("uz", "en", "ru", "auto"):
        raise ValueError("Sozlamalarni tekshiring.")
    if not 1 <= count <= 5 or seconds not in (15, 30, 60):
        raise ValueError("Lavha soni yoki davomiyligi noto‘g‘ri.")
    source = folder / f"{folder.name}.mp4"
    if url:
        link = validate_youtube_url(url)
        if not re.search(r"(?:youtu\.be/|/shorts/|/watch\?v=)[\w-]{11}(?:[?&#]|$)", link):
            raise ValueError("Bitta YouTube videosi havolasini kiriting.")
        Path(download_youtube_local(link, out_dir=str(folder))).rename(source)
    srt = folder / "input.srt"
    transcript = (_load_srt_cache(srt) if srt.exists() else
                  transcribe_local(str(source), None if language == "auto" else language))
    duration = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(source)]))
    lines = sorted((dict(x, end=min(x["end"], duration)) for x in transcript["segments"]
                    if 0 <= x["start"] < min(x["end"], duration) and x["text"].strip()),
                   key=lambda x: x["start"])
    if not lines:
        raise ValueError("Nutq topilmadi. Til yoki SRT vaqtlarini tekshiring.")
    outputs = []
    for index, (start, end) in enumerate(select(lines, count, seconds), 1):
        name = platform.lower().replace(" ", "-") + f"-{index}.mp4"
        filters = "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1"
        if subtitles:
            (folder / "text.ass").write_text(captions(lines, start, end), encoding="utf8")
            filters += ",ass=text.ass"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", str(start),
                        "-i", str(source), "-t", str(end-start), "-vf", filters,
                        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-movflags", "+faststart", name],
                       cwd=folder, check=True)
        outputs.append(folder / name)
    return outputs
