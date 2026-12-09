from pathlib import Path
from downloader import download_batch
from menu_flow import delete_flow, history_menu_flow, list_menu_flow, prompt_save_urls, select_urls_flow, toggle_favorite_flow
import storage
from rich.console import Console

from table_utils import print_saved_table

console = Console()

def main() -> None:
    storage.init_db()

    while True:
        console.print(
            "\n[bold]1.[/bold] Download URLs  "
            "[bold]2.[/bold] Save URL  "
            "[bold]3.[/bold] Toggle Favorite  "
            "[bold]4.[/bold] Search  "
            "[bold]5.[/bold] List  "
            "[bold]6.[/bold] History  "
            "[bold]7.[/bold] Delete  "
            "[bold]0.[/bold] Exit"
        )
        choice = input("Choose action [1]: ").strip() or "1"

        if choice == "0":
            break
        elif choice == "1":
            try:
                urls = select_urls_flow()
            except FileNotFoundError as err:
                console.print(f"[red]{err}[/red]")
                continue
            if not urls:
                continue

            media_type = input("Media type ('video' or 'audio') [video]: ").strip().lower() or "video"
            if media_type not in {"video", "audio"}:
                console.print("[red]Invalid media type.[/red]")
                continue

            default_fmt = "mp3" if media_type == "audio" else "mp4"
            output_format = input(f"Format [{default_fmt}]: ").strip().lower() or default_fmt
            output_dir = Path("downloads") / media_type
            download_batch(urls, media_type, output_format, output_dir)
            prompt_save_urls(urls)

        elif choice == "2":
            url = input("YouTube URL: ").strip()
            nickname = input("Nickname (press Enter to skip): ").strip()
            group = input("Group (optional, press Enter to skip): ").strip()
            fav = input("Add to favorites? (y/N): ").strip().lower() == "y"        
            
            if url:
                storage.save_url(url, nickname or "-", group, fav)
                label = f" in group '{group}'" if group else ""
                console.print(f"[green]Saved '{nickname or url}'{label}.[/green]")

        elif choice == "3":
            toggle_favorite_flow()

        elif choice == "4":
            query = input("Search: ").strip()
            print_saved_table(storage.search_urls(query), f"Results for '{query}'")

        elif choice == "5":
            list_menu_flow()

        elif choice == "6":
            history_menu_flow()

        elif choice == "7":
            delete_flow()

if __name__ == "__main__":
    main()