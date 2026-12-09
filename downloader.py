from pathlib import Path
import yt_dlp
from rich.console import Console
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskProgressColumn,
    TextColumn,
)
import storage

console = Console()

class SilentLogger:
    def debug(self, msg: str) -> None:
        pass

    def warning(self, msg: str) -> None:
        pass

    def error(self, msg: str) -> None:
        pass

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


def build_ydl_options(
    media_type: str,
    output_format: str,
    output_dir: Path,
    progress_hook=None,
) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    outtmpl = str(output_dir / "%(title)s [%(id)s].%(ext)s")

    opts: dict = {
        "outtmpl": outtmpl,
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "logger": SilentLogger(),
        "progress_hooks": [progress_hook] if progress_hook else [],
    }

    if media_type == "audio":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": output_format,
                "preferredquality": "192",
            }
        ]
    else:
        opts["format"] = "bestvideo+bestaudio/best"
        opts["merge_output_format"] = output_format

    return opts


def format_speed(speed: float | None) -> str:
    if not speed:
        return "-- MB/s"
    if speed >= 1024 * 1024:
        return f"{speed / (1024 * 1024):.1f} MB/s"
    return f"{speed / 1024:.1f} KB/s"


def download_batch(urls: list[str], media_type: str, output_format: str, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    errors: list[tuple[str, str]] = []

    progress = Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        TextColumn("[cyan]{task.fields[speed]}"),
        console=console,
    )

    with progress:
        task_id = progress.add_task("Starting...", total=len(urls), speed="-- MB/s")

        for index, url in enumerate(urls, start=1):
            progress.update(task_id, description=f"[{index}/{len(urls)}] {url}", speed="-- MB/s")

            try:
                if is_already_downloaded(url, output_dir, output_format):
                    progress.console.print(f"[dim]Skipped (already exists): {url}[/dim]")
                    progress.update(task_id, advance=1)
                    storage.record_history(url, media_type, output_format, "skipped")
                    continue

                def on_progress(d: dict) -> None:
                    if d["status"] == "downloading":
                        progress.update(task_id, speed=format_speed(d.get("speed")))
                    elif d["status"] == "finished":
                        progress.update(
                            task_id,
                            description=f"[yellow][{index}/{len(urls)}] Converting: {url}",
                            speed="-- MB/s",
                        )

                ydl_opts = build_ydl_options(media_type, output_format, output_dir, on_progress)
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                progress.update(task_id, advance=1)
                storage.record_history(url, media_type, output_format, "success")

            except yt_dlp.utils.DownloadError as err:
                progress.console.print(f"[red]Failed [{index}/{len(urls)}]: {url}[/red]")
                errors.append((url, str(err)))
                progress.update(task_id, advance=1)
                
                storage.record_history(url, media_type, output_format, "failed")

        progress.update(task_id, description="[green]Batch complete", speed="")

    if errors:
        console.print("\n[bold red]Download Errors:[/bold red]")
        for failed_url, message in errors:
            console.print(f"  • [bold]{failed_url}[/bold]\n    [red]{message}[/red]")