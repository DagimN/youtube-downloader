# YouTube Audio & Video Downloader

A batch YouTube downloader built with Python, [`yt-dlp`](https://github.com/yt-dlp/yt-dlp), and [`uv`](https://docs.astral.sh/uv/). It supports downloading multiple URLs from an interactive prompt or a text file, choosing between video and audio formats, and skipping media that has already been downloaded.

## Features

- **Audio or Video Selection**: Download video (`mp4`, `mkv`, `webm`) or extract audio (`mp3`, `m4a`, `wav`, `flac`).
- **Batch Input**: Paste URLs directly at the prompt (one per line or comma-separated) or load them from a `urls.txt` file.
- **Separate Duplicate Checking**: Checks `downloads/audio/` and `downloads/video/` independently by YouTube video ID and file extension, so downloading a video as audio will not skip downloading it as video later.
- **Resilient Batching**: Logs download errors for individual URLs without stopping the rest of the queue.

## Prerequisites

- Python 3.10 or higher
- [`uv`](https://docs.astral.sh/uv/) package manager
- `ffmpeg` installed on your system `PATH` (required for merging 1080p+ video/audio streams and converting audio formats)

### Installing `ffmpeg`

| Operating System | Command                      |
| :--------------- | :--------------------------- |
| macOS (Homebrew) | `brew install ffmpeg`        |
| Ubuntu / Debian  | `sudo apt install ffmpeg`    |
| Windows (winget) | `winget install Gyan.FFmpeg` |

## Project Structure

```text
yt-downloader/
├── .venv/
├── .python-version
├── downloads/
│   ├── audio/
│   └── video/
├── downloader.py
├── pyproject.toml
├── urls.txt
└── uv.lock
```

## Setup

1. _(Optional)_ Create a `urls.txt` file in the project root with one URL per line. Blank lines and lines starting with `#` are ignored:

```text
# Music
https://www.youtube.com/watch?v=dQw4w9WgXcQ

# Talks
https://www.youtube.com/watch?v=9bZkp7q19f0
```

## Usage

Run the script with `uv`:

```bash
uv run main.py
```

Follow the interactive prompts:

1. **URL Source**: Choose `file` (defaults to `urls.txt`) or `prompt` to paste URLs directly.
2. **Media Type**: Choose `video` or `audio`.
3. **Output Format**:
   - For **video**: `mp4`, `mkv`, or `webm` (defaults to `mp4`).
   - For **audio**: `mp3`, `m4a`, `wav`, or `flac` (defaults to `mp3`).

Downloaded files are saved using the template `%(title)s [%(id)s].%(ext)s` inside `downloads/video/` or `downloads/audio/`.

## Maintenance

YouTube periodically updates its streaming endpoints. If downloads fail, upgrade `yt-dlp` to the latest version:

```bash
uv lock --upgrade-package yt-dlp
uv sync
```

## Note

Only download content you own or have permission to save under YouTube's Terms of Service.
