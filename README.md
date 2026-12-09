# YouTube Audio & Video Downloader

A CLI batch YouTube downloader built with Python, [`yt-dlp`](https://github.com/yt-dlp/yt-dlp), [`rich`](https://github.com/Textualize/rich), and [`uv`](https://docs.astral.sh/uv/). It supports downloading multiple URLs as audio or video with a single batch progress bar, live transfer rate, and a local SQLite database for history, favorites, nicknames, search, and URL grouping.

## Features

- **Audio or Video Selection**: Download video (`mp4`, `mkv`, `webm`) or extract audio (`mp3`, `m4a`, `wav`, `flac`).
- **Flexible Batch Input**: Load URLs from a `urls.txt` file, paste them at the prompt, or pull directly from saved groups, favorites, or search results.
- **Single Batch Progress Bar**: Displays overall batch completion (`0%` to `100%`) and live transfer rate (`MB/s` or `KB/s`), then prints an error summary with the associated URLs only if any downloads fail.
- **Separate Duplicate Checking**: Checks `downloads/audio/` and `downloads/video/` independently by YouTube video ID and file extension, and automatically creates missing output directories.
- **Saved URLs, Nicknames & Optional Groups**: Save URLs with a nickname and an optional group, and get prompted after downloading to save any new URLs not already in your library.
- **Favorites & Batch Actions**: Star/unstar favorites and delete saved URLs using single or comma-separated IDs (or delete entire groups with an option to keep or remove their URLs).
- **Search & Listing**: Search saved items by nickname or URL, and browse saved URLs, groups (with item counts), or favorites from the List sub-menu.
- **Download History**: Automatically logs every download (`success`, `skipped`, `failed`) with UTC timestamp, nickname, URL, media type, and format, with options to view or clear history.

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
├── main.py
├── menu_flow.py
├── storage.py
├── table_utils.py
├── pyproject.toml
├── urls.txt
├── utils.py
└── uv.lock
```

## Setup

_(Optional)_ Create a `urls.txt` file in the project root with one URL per line. Blank lines and lines starting with `#` are ignored:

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

Use the interactive menu to manage and download your library:

1. **Download URLs**: Pick a source (`file`, `prompt`, `group`, `favorites`, or `search`), choose `video` (`mp4`, `mkv`, `webm`) or `audio` (`mp3`, `m4a`, `wav`, `flac`), and optionally save any newly downloaded URLs afterward.
2. **Save URL**: Add a URL with a nickname, optional group, and favorite flag.
3. **Toggle Favorite**: Find URLs by nickname/URL or list all, then toggle one or more IDs (e.g., `1, 3, 5`).
4. **Search**: Search saved items by nickname or URL.
5. **List**: Sub-menu to view all saved URLs, available groups with counts, or favorites.
6. **History**: Sub-menu to view recent download history (showing both nickname and URL) or clear all history.
7. **Delete**: Delete one or more saved URLs by comma-separated IDs, or delete a group (with the option to keep or delete its URLs).

Downloaded files are saved using the template `%(title)s [%(id)s].%(ext)s` inside `downloads/video/` or `downloads/audio/`.

## Maintenance

YouTube periodically updates its streaming endpoints. If downloads fail, upgrade `yt-dlp` to the latest version:

```bash
uv lock --upgrade-package yt-dlp
uv sync
```

## Note

Only download content you own or have permission to save under YouTube's Terms of Service.
