# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A single-file Python script (`yt-screenshot.py`) that periodically captures screenshots from a YouTube livestream at configurable intervals.

## Dependencies

- **yt-dlp** — extracts direct stream URLs from YouTube
- **ffmpeg** — captures individual frames from the stream

Install into a venv:
```bash
python3 -m venv .venv
.venv/bin/pip install yt-dlp
brew install ffmpeg          # macOS
sudo apt install ffmpeg      # Linux
```

## Running

```bash
.venv/bin/python yt-screenshot.py                          # defaults: NASA stream, 60s interval, ./screenshots output
.venv/bin/python yt-screenshot.py --url "https://www.youtube.com/watch?v=ID" --interval 30 --output ./out
```

Stop with Ctrl+C — prints a capture summary on exit.

## Architecture

All logic lives in `yt-screenshot.py` with four functions:

- `get_stream_url()` — shells out to `yt-dlp` to resolve the direct MP4 stream URL
- `capture_screenshot()` — shells out to `ffmpeg` to grab one JPEG frame from the stream
- `run()` — the main loop: calls `get_stream_url()` periodically (every N captures, default 30) because live stream URLs expire after ~6 hours, and `capture_screenshot()` on each tick
- `main()` — argparse CLI wiring

Output files are named `screenshot_YYYYMMDD_HHMMSS.jpg` in the specified output directory.
