from pathlib import Path
import yt_dlp

def get_urls_from_prompt() -> list[str]:
    print("Enter YouTube URLs (one per line, or comma-separated).")
    print("Press Enter on an empty line when finished:")

    urls: list[str] = []
    while True:
        line = input("> ").strip()
        if not line:
            break
        parts = [u.strip() for u in line.split(",") if u.strip()]
        urls.extend(parts)

    return urls

def get_urls_from_file(file_path: Path) -> list[str]:
    if not file_path.is_file():
        raise FileNotFoundError(f"URL file not found: {file_path}")

    urls: list[str] = []
    with file_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [u.strip() for u in line.split(",") if u.strip()]
            urls.extend(parts)

    return urls

def build_ydl_options(media_type: str, output_format: str, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(output_dir / "%(title)s [%(id)s].%(ext)s")

    if media_type == "audio":
        return {
            "format": "bestaudio/best",
            "outtmpl": outtmpl,
            "ignoreerrors": False,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": output_format,  # mp3, m4a, wav, flac
                    "preferredquality": "192",
                }
            ],
        }

    # Video mode: download best video + best audio and remux/merge to chosen container
    return {
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": output_format,  # mp4, mkv, webm
        "outtmpl": outtmpl,
        "ignoreerrors": False,
    }

def is_already_downloaded(url: str, output_dir: Path, output_format: str) -> bool:
    if not output_dir.exists():
        return False

    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    # Skip pre-check for playlists so yt-dlp can evaluate individual entries
    if not info or "entries" in info:
        return False

    video_id = info.get("id")
    if not video_id:
        return False

    target_tag = f"[{video_id}]"
    target_ext = f".{output_format.lower()}"

    return any(
        file.is_file() and target_tag in file.stem and file.suffix.lower() == target_ext
        for file in output_dir.iterdir()
    )

def download_batch(urls: list[str], media_type: str, output_format: str, output_dir: Path) -> None:
    ydl_opts = build_ydl_options(media_type, output_format, output_dir)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for url in urls:
            try:
                if is_already_downloaded(url, output_dir, output_format):
                    print(f"\nSkipping (already downloaded as {media_type}/{output_format}): {url}")
                    continue
                
                print(f"\nDownloading: {url}")
                ydl.download([url])
            except yt_dlp.utils.DownloadError as err:
                print(f"Failed to download {url}: {err}")


def main() -> None:
    source = input("Load URLs from 'file' or 'prompt'? [file]: ").strip().lower() or "file"

    if source == "file":
        path_input = input("Path to URL file [urls.txt]: ").strip() or "urls.txt"
        try:
            urls = get_urls_from_file(Path(path_input))
        except FileNotFoundError as err:
            print(err)
            return
    elif source == "prompt":
        urls = get_urls_from_prompt()
    else:
        print("Invalid choice. Enter 'file' or 'prompt'.")
        return
    
    if not urls:
        print("No URLs provided. Exiting.")
        return

    media_type = input("Choose media type ('video' or 'audio') [video]: ").strip().lower() or "video"
    if media_type not in {"video", "audio"}:
        print("Invalid media type. Choose 'video' or 'audio'.")
        return

    if media_type == "audio":
        output_format = input("Choose audio format ('mp3', 'm4a', 'wav', 'flac') [mp3]: ").strip().lower() or "mp3"
    else:
        output_format = input("Choose video format ('mp4', 'mkv', 'webm') [mp4]: ").strip().lower() or "mp4"

    output_dir = Path("downloads") / media_type
    download_batch(urls, media_type, output_format, output_dir)
    print(f"\nDone. Files saved to {output_dir.resolve()}")


if __name__ == "__main__":
    main()