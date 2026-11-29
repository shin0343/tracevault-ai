# TraceVault AI English judge demo

Runtime is 96.8 seconds. The video is 1920 × 1080 H.264 at 25 fps with 48 kHz AAC and burned-in English captions. The adjacent SRT provides a separate caption file.

| Time | Visual evidence |
|---|---|
| 00:00–00:13 | The recorded QNX console and its 3.24 ms measured peak |
| 00:13–00:31 | The C++ queue, native QNX message transport and archive framing |
| 00:31–00:42 | The original `qnx-demo.webm` console recording, cropped and sped up to fit the narration |
| 00:42–00:55 | Real event 147 and a separately captured kernel trace excerpt |
| 00:55–01:14 | The nine-run 3,200-byte QNX holdout from `benchmarks/qnx-x86_64-reserve/physical.csv` |
| 01:14–01:27 | Storage loss at the 50% ceiling and p99 overhead from the emulated measurement pairs |
| 01:27–01:36.8 | Public Codelab and source |

The English narration was generated locally with Qwen3-TTS from the entrant's own voice reference. The private reference, model cache and intermediate takes stay outside the repository. No music was used. Original execution footage is in the parent directory. Measurements and trace logs are linked from the [QNX evaluation](../../../docs/evaluation/QNX_REPORT.md).

`narration.json` holds the recording script. The renderer needs FFmpeg with libx264, Python Playwright and Chromium, and a directory of mastered narration WAVs with corresponding recognition word timestamps. For each scene, use `01.wav` and `words/01.json`, with timestamps stored in `words` as objects containing `word`, `start` and `end`. The HTML scenes and public console recording compose with any equivalent recording of the narration.

```sh
python3 submission/video/judge/render.py \
  --audio /path/to/mastered-narration \
  --work /path/to/render-work \
  --output submission/video/TraceVault-QNX-judge.mp4
```

Pass `--chrome` with an installed executable when Playwright's Chromium is unavailable. The published MP4 decodes end to end and both streams run 96.8 seconds. Its integrated loudness is −16.8 LUFS and its measured true peak is −1.7 dBTP.
