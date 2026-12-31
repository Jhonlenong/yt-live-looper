#!/usr/bin/env python3
"""Loop a visual + an audio playlist to YouTube Live over RTMP.

The stream key is read from the YOUTUBE_STREAM_KEY environment variable
only. It is never printed, logged, or written to disk by this tool.

Example (dry run, prints the ffmpeg command with the key redacted):
    YOUTUBE_STREAM_KEY=dummy python3 yt_live_looper.py \
        --visual loop.mp4 --audio playlist.mp3 --minutes 30 --dry-run
"""
import argparse
import os
import shlex
import subprocess
import sys

RTMP_BASE = "rtmp://a.rtmp.youtube.com/live2"


def build_command(visual, audio, minutes, width, height, fps, video_kbps, audio_kbps, key):
    seconds = int(minutes * 60)
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={fps},format=yuv420p"
    )
    return [
        "ffmpeg", "-hide_banner",
        "-stream_loop", "-1", "-i", visual,
        "-stream_loop", "-1", "-i", audio,
        "-t", str(seconds),
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast",
        "-b:v", f"{video_kbps}k", "-maxrate", f"{video_kbps}k",
        "-bufsize", f"{video_kbps * 2}k",
        "-g", str(fps * 2), "-keyint_min", str(fps * 2),
        "-c:a", "aac", "-b:a", f"{audio_kbps}k", "-ar", "44100", "-ac", "2",
        "-f", "flv", f"{RTMP_BASE}/{key}",
    ]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--visual", required=True, help="Looping visual file (mp4/gif/image video)")
    p.add_argument("--audio", required=True, help="Audio playlist file (mp3/wav)")
    p.add_argument("--minutes", type=float, default=30, help="Stream length in minutes (default 30)")
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--video-kbps", type=int, default=2500)
    p.add_argument("--audio-kbps", type=int, default=128)
    p.add_argument("--dry-run", action="store_true", help="Print the command (key redacted) and exit")
    args = p.parse_args()

    key = os.environ.get("YOUTUBE_STREAM_KEY", "")
    if not key:
        sys.exit("Set YOUTUBE_STREAM_KEY in the environment first (never pass it as an argument).")
    for path in (args.visual, args.audio):
        if not os.path.isfile(path):
            sys.exit(f"File not found: {path}")

    cmd = build_command(args.visual, args.audio, args.minutes, args.width,
                        args.height, args.fps, args.video_kbps, args.audio_kbps, key)
    if args.dry_run:
        redacted = [c.replace(key, "***") for c in cmd]
        print(shlex.join(redacted))
        return
    print(f"Streaming {args.minutes:g} minutes to YouTube Live... Ctrl+C to stop early.")
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("Stopped.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg exited with code {e.returncode}")


if __name__ == "__main__":
    main()
