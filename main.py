from pathlib import Path
from downloader import download_batch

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