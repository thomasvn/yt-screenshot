#!/usr/bin/env python3
"""
Periodic YouTube Livestream Screenshot Capture
-----------------------------------------------
Captures screenshots from a YouTube livestream at a set interval.

Requirements:
    pip install yt-dlp
    brew install ffmpeg        # macOS
    sudo apt install ffmpeg    # Linux/Ubuntu

Usage:
    python yt-screenshot.py
    python yt-screenshot.py --url "https://www.youtube.com/watch?v=m3kR2KK8TEs" --interval 60 --output ./screenshots
"""

import subprocess
import time
import os
import argparse
from datetime import datetime


def get_stream_url(youtube_url: str) -> str:
    """Use yt-dlp to resolve the best direct video stream URL."""
    print(f"[*] Resolving stream URL for: {youtube_url}")
    result = subprocess.run(
        [
            "yt-dlp",
            "--get-url",
            "-f",
            "best[ext=mp4]/best",  # prefer mp4, fall back to best
            youtube_url,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    url = result.stdout.strip().splitlines()[0]  # take the first URL if multiple
    print(f"[+] Stream URL resolved successfully.")
    return url


def capture_screenshot(stream_url: str, output_path: str) -> bool:
    """Use ffmpeg to grab a single frame from the live stream."""
    result = subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",  # suppress verbose output
            "-i",
            stream_url,  # input: live stream URL
            "-frames:v",
            "1",  # capture exactly 1 frame
            "-q:v",
            "2",  # high quality JPEG (1=best, 31=worst)
            "-y",  # overwrite output file if it exists
            output_path,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"[!] ffmpeg error: {result.stderr.strip()}")
        return False
    return True


def run(youtube_url: str, interval: int, output_dir: str, refresh_url_every: int):
    """Main loop: capture a screenshot every `interval` seconds."""
    os.makedirs(output_dir, exist_ok=True)
    print(f"[*] Saving screenshots to: {os.path.abspath(output_dir)}")
    print(f"[*] Interval: every {interval} seconds")
    print(f"[*] Press Ctrl+C to stop.\n")

    stream_url = None
    capture_count = 0

    try:
        while True:
            # Re-resolve the stream URL periodically (live URLs expire after ~6 hours)
            if stream_url is None or capture_count % refresh_url_every == 0:
                try:
                    stream_url = get_stream_url(youtube_url)
                except subprocess.CalledProcessError as e:
                    print(f"[!] Failed to resolve stream URL: {e.stderr.strip()}")
                    print(f"    Retrying in {interval} seconds...")
                    time.sleep(interval)
                    continue

            # Build a timestamped filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.jpg"
            output_path = os.path.join(output_dir, filename)

            print(
                f"[{timestamp}] Capturing screenshot #{capture_count + 1}...", end=" "
            )
            success = capture_screenshot(stream_url, output_path)

            if success:
                size_kb = os.path.getsize(output_path) / 1024
                print(f"Saved → {filename} ({size_kb:.1f} KB)")
                capture_count += 1
            else:
                print("Failed. Will retry next interval.")
                # Force URL refresh on next iteration if capture fails
                stream_url = None

            time.sleep(interval)

    except KeyboardInterrupt:
        print(
            f"\n[*] Stopped. Captured {capture_count} screenshot(s) in: {os.path.abspath(output_dir)}"
        )


def main():
    parser = argparse.ArgumentParser(
        description="Periodically screenshot a YouTube livestream."
    )
    parser.add_argument(
        "--url",
        default="https://www.youtube.com/watch?v=m3kR2KK8TEs",
        help="YouTube livestream URL (default: NASA Artemis II stream)",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Seconds between screenshots (default: 60)",
    )
    parser.add_argument(
        "--output",
        default="./screenshots",
        help="Directory to save screenshots (default: ./screenshots)",
    )
    parser.add_argument(
        "--refresh-url-every",
        type=int,
        default=30,
        help="Re-resolve the stream URL every N captures (default: 30, ~every 30 min at 60s interval)",
    )
    args = parser.parse_args()

    run(
        youtube_url=args.url,
        interval=args.interval,
        output_dir=args.output,
        refresh_url_every=args.refresh_url_every,
    )


if __name__ == "__main__":
    main()
