#!/usr/bin/env python3
"""Render the judge demo from already-mastered narration and aligned word timings."""
import argparse
import json
import re
import subprocess
import wave
from difflib import SequenceMatcher
from pathlib import Path

from playwright.sync_api import sync_playwright

FPS = 25
WIDTH, HEIGHT = 1920, 1080
LEAD = 0.20
TAIL = 0.44
HERE = Path(__file__).resolve().parent
VIDEO = HERE.parent


def run(*args):
    subprocess.run([str(arg) for arg in args], check=True)


def ffmpeg(*args):
    run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args)


def display_text(sentence):
    for spoken, written in (
        ("Q N X", "QNX"), ("Trace Vault", "TraceVault"),
        ("held out", "held-out"), ("thirty two hundred", "3,200"),
        ("two hundred seventy", "270"), ("ninety nine", "99"),
        ("twenty eight", "28"), ("eleven percent", "11%"),
    ):
        sentence = sentence.replace(spoken, written)
    return sentence


def caption_cues(sentence, words):
    """Align script spellings to the recognition timestamps, then group into phrases."""
    tokens = display_text(sentence).split()

    def key(token):
        return re.sub(r"[^a-z0-9]", "", token.lower())

    matcher = SequenceMatcher(None, [key(t) for t in tokens],
                              [key(w["word"]) for w in words], autojunk=False)
    times = []
    for kind, start, end, heard_start, heard_end in matcher.get_opcodes():
        if kind == "equal":
            times.extend((item["start"], item["end"]) for item in words[heard_start:heard_end])
        elif end > start:
            left = words[heard_start]["start"] if heard_start < len(words) else words[-1]["end"]
            right = words[heard_end - 1]["end"] if heard_end > heard_start else left
            step = max(0.0, right - left) / (end - start)
            times.extend((left + step * i, left + step * (i + 1)) for i in range(end - start))

    chunks = []
    start = 0
    for i, token in enumerate(tokens):
        text = " ".join(tokens[start:i + 1])
        next_text = " ".join(tokens[start:i + 2])
        end_of_phrase = token.endswith((".", "?", "!")) or (token.endswith(",") and len(text) >= 24)
        if end_of_phrase or len(next_text) > 62 or i == len(tokens) - 1:
            chunks.append((times[start][0] + LEAD, times[i][1] + LEAD, text))
            start = i + 1
    return chunks


def phase_at(scene, position):
    thresholds = {2: (0.18, 0.36, 0.60), 3: (0.20,), 4: (0.67,),
                  5: (0.64,), 6: (0.35,)}
    return sum(position >= step for step in thresholds.get(scene, ()))


def frame_schedule(scene, duration, cues):
    end_frame = round(duration * FPS)
    segment = {0: "", end_frame: ""}
    for index, (start, end, text) in enumerate(cues):
        start_frame = round(start * FPS)
        next_cue = round(cues[index + 1][0] * FPS) if index + 1 < len(cues) else end_frame
        end_frame_cue = min(next_cue, max(start_frame + 20, round((end + 0.14) * FPS)))
        segment[start_frame] = text
        if end_frame_cue < next_cue:
            segment[end_frame_cue] = ""
    # Visual changes have their own timing even when a caption straddles them.
    edges = set(segment)
    for frame in range(1, end_frame):
        if phase_at(scene, frame / end_frame) != phase_at(scene, (frame - 1) / end_frame):
            edges.add(frame)
    track = []
    caption = ""
    sorted_edges = sorted(edges)
    for start_frame, stop_frame in zip(sorted_edges, sorted_edges[1:]):
        caption = segment.get(start_frame, caption)
        track.append((start_frame, stop_frame, phase_at(scene, start_frame / end_frame), caption))
    return track


def render_scene(browser, job, words, wav_path, scene_dir):
    scene = int(job["id"])
    with wave.open(str(wav_path)) as audio:
        narration_duration = audio.getnframes() / audio.getframerate()
    frames = round((LEAD + narration_duration + TAIL) * FPS)
    duration = frames / FPS
    cues = caption_cues(job["text"], words)
    shots = frame_schedule(scene, duration, cues)
    concat = []
    caption = None
    for number, (start, end, phase, text) in enumerate(shots):
        png = scene_dir / f"{number:03}.png"
        browser.evaluate("([scene, phase, caption]) => draw(scene, phase, caption)", [scene, phase, text])
        browser.evaluate("Promise.all([...document.images].map(img => img.decode()))")
        if browser.locator(".caption span").evaluate("(el) => el.scrollWidth > 1740"):
            raise ValueError(f"Caption outside safe width: {text}")
        browser.screenshot(path=png, animations="disabled")
        concat.extend((f"file {png.name}", f"duration {(end - start) / FPS:.3f}"))
        caption = png
    concat.append(f"file {caption.name}")
    manifest = scene_dir / "frames.txt"
    manifest.write_text("\n".join(concat) + "\n")
    sources = ["-f", "concat", "-safe", "0", "-i", manifest]
    graph = ["-vf", "fps=25,format=yuv420p"]
    if scene == 3:
        footage_duration = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
             "default=nw=1:nk=1", str(VIDEO / "qnx-demo.webm")], text=True))
        sources.extend(["-i", VIDEO / "qnx-demo.webm"])
        graph = ["-filter_complex",
                 f"[0:v]fps=25[deck];[1:v]setpts={duration / footage_duration:.8f}*PTS,"
                 "crop=1100:754:0:0,scale=1064:730,setsar=1,fps=25[clip];"
                 "[deck][clip]overlay=80:153:repeatlast=1,format=yuv420p[v]", "-map", "[v]"]
    ffmpeg(*sources, *graph, "-frames:v", frames, "-an", "-c:v", "libx264",
           "-crf", "18", "-preset", "fast", "-threads", "4", scene_dir / "clip.mp4")
    ffmpeg("-i", wav_path, "-af", f"adelay={round(1000 * LEAD)},apad,atrim=duration={duration}",
           "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", scene_dir / "narration.wav")
    return duration, [(start / FPS, end / FPS, text)
                      for start, end, _, text in shots if text]


def srt_time(time):
    seconds, millis = divmod(round(time * 1000), 1000)
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes // 60:02}:{minutes % 60:02}:{seconds:02},{millis:03}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", type=Path, required=True, help="contains 01.wav and words/01.json etc.")
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--chrome", help="Chromium executable path if Playwright has no bundled browser")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    jobs = json.loads((HERE / "narration.json").read_text())
    captions = []
    video_lines, audio_lines = [], []
    offset = 0.0
    with sync_playwright() as playwright:
        chrome = playwright.chromium.launch(executable_path=args.chrome)
        page = chrome.new_page(viewport={"width": WIDTH, "height": HEIGHT},
                               device_scale_factor=1)
        page.goto((HERE / "scenes.html").as_uri(), wait_until="load")
        for job in jobs:
            ident = job["id"]
            scene_dir = work / ident
            scene_dir.mkdir(exist_ok=True)
            wav_path = args.audio / f"{ident}.wav"
            words = json.loads((args.audio / "words" / f"{ident}.json").read_text())["words"]
            duration, cues = render_scene(page, job, words, wav_path, scene_dir)
            for start, end, text in cues:
                if captions and captions[-1][2] == text and abs(captions[-1][1] - (offset + start)) < 0.001:
                    captions[-1] = (captions[-1][0], offset + end, text)
                else:
                    captions.append((offset + start, offset + end, text))
            video_lines.append(f"file {ident}/clip.mp4")
            audio_lines.append(f"file {ident}/narration.wav")
            print(f"{ident} {offset:.2f}–{offset+duration:.2f} s", flush=True)
            offset += duration
    if not offset < 180:
        raise ValueError("Devpost requires a video under three minutes")
    visuals, voice = work / "visuals.txt", work / "voice.txt"
    visuals.write_text("\n".join(video_lines) + "\n")
    voice.write_text("\n".join(audio_lines) + "\n")
    args.output.with_suffix(".en.srt").write_text("\n".join(
        f"{i}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n"
        for i, (start, end, text) in enumerate(captions, start=1)
    ))
    ffmpeg("-f", "concat", "-safe", "0", "-i", visuals, "-f", "concat", "-safe", "0", "-i", voice,
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
           "-af", "loudnorm=I=-16:TP=-1.9:LRA=9,aresample=48000", "-movflags", "+faststart", args.output)


if __name__ == "__main__":
    main()
