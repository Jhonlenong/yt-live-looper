# yt-live-looper

Loop a visual and an audio playlist to YouTube Live over RTMP — made for
ambience / sleep-music channels that run a fixed-length live session
(for example 30 minutes) from a small cloud box instead of a desktop PC.

Sponsored by [Sandcovery](https://www.sandcovery.com).

## Requirements

- Python 3.9+
- ffmpeg with libx264

## Usage

The stream key is read from an environment variable only. Never commit it,
never paste it into chat, and never pass it as a command-line argument.

```bash
export YOUTUBE_STREAM_KEY="your-key-from-youtube-studio"
python3 yt_live_looper.py --visual loop.mp4 --audio playlist.mp3 --minutes 30
```

Check the exact ffmpeg command first (the key is redacted in the output):

```bash
python3 yt_live_looper.py --visual loop.mp4 --audio playlist.mp3 --minutes 30 --dry-run
```

Options: `--width`, `--height`, `--fps`, `--video-kbps`, `--audio-kbps`.
Defaults are 1280x720, 30 fps, 2500 kbps video, 128 kbps audio — a
low-spec profile that runs comfortably on a 2 vCPU box.

Set the title, description, thumbnail, and AI-content disclosure in
YouTube Studio when you create the live broadcast.

## License

MIT — see [LICENSE](LICENSE).
