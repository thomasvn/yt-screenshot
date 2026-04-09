# yt-screenshot

Periodically captures screenshots from a YouTube livestream.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install yt-dlp
brew install ffmpeg
```

## Usage

```bash
caffeinate .venv/bin/python yt-screenshot.py \
  --url "https://www.youtube.com/watch?v=m3kR2KK8TEs" \
  --interval 60 \
  --output ./screenshots
```

`caffeinate` prevents your Mac from sleeping during long captures. Stop with Ctrl+C.
