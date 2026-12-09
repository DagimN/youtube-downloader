from pathlib import Path
import storage
from rich.console import Console

from table_utils import print_groups_table, print_history_table, print_saved_table
from utils import get_urls_from_file, get_urls_from_prompt, parse_ids

console = Console()

def history_menu_flow() -> None:
    console.print("\n[bold]History:[/bold]  [bold]1.[/bold] View History  [bold]2.[/bold] Clear History  [bold]0.[/bold] Back")
    sub = input("Choose history option [1]: ").strip() or "1"

    if sub == "1":
        print_history_table()
    elif sub == "2":
        if input("Clear all download history? (y/N): ").strip().lower() == "y":
            deleted = storage.clear_history()
            console.print(f"[green]Cleared {deleted} history record(s).[/green]")
        else:
            console.print("[dim]Cancelled.[/dim]")
    elif sub != "0":
        console.print("[red]Invalid option.[/red]")

def select_urls_flow() -> list[str]:
    source = (
        input("Source ('file', 'prompt', 'group', 'favorites', 'search') [file]: ")
        .strip()
        .lower()
        or "file"
    )

    if source == "file":
        path_input = input("Path to URL file [urls.txt]: ").strip() or "urls.txt"
        return get_urls_from_file(Path(path_input))
    if source == "prompt":
        return get_urls_from_prompt()
    if source == "group":
        groups = storage.list_groups()
        console.print(f"Available groups: {', '.join(groups) or 'None'}")
        group = input("Group name: ").strip()
        rows = storage.get_urls_by_group(group)
        print_saved_table(rows, f"Group: {group}")
        return [r["url"] for r in rows]
    if source == "favorites":
        rows = storage.get_favorites()
        print_saved_table(rows, "Favorites")
        return [r["url"] for r in rows]
    if source == "search":
        query = input("Search nickname or URL: ").strip()
        rows = storage.search_urls(query)
        print_saved_table(rows, f"Search: '{query}'")
        return [r["url"] for r in rows]

    console.print("[red]Invalid source.[/red]")
    return []

def prompt_save_urls(urls: list[str]) -> None:
    unsaved_urls = [u for u in urls if not storage.is_url_saved(u)]
    if not unsaved_urls:
        return

    if input(f"\nSave {len(unsaved_urls)} new URL(s)? (y/N): ").strip().lower() != "y":
        return

    for url in unsaved_urls:
        console.print(f"\n[bold]{url}[/bold]")
        nickname = input("Nickname (press Enter to skip): ").strip()
        group = input("Group (optional, press Enter to skip): ").strip()
        fav = input("Add to favorites? (y/N): ").strip().lower() == "y"
        storage.save_url(url, nickname or "-", group, fav)
        console.print(f"[green]Saved '{nickname or url}'.[/green]")
        
def delete_flow() -> None:
    target = input("Delete a 'url' or a 'group'? [url]: ").strip().lower() or "url"

    if target == "url":
        query = input("Search nickname (or press Enter to list all): ").strip()
        rows = storage.search_by_nickname(query) if query else storage.list_all_urls()
        print_saved_table(rows, "Saved URLs")
        if not rows:
            return

        raw_ids = input("Enter ID(s) to toggle favorite (comma-separated, or Enter to cancel): ").strip()
        ids = parse_ids(raw_ids)
        if not ids:
            return

        for url_id in ids:
            if storage.delete_url(url_id):
                console.print(f"[green]Deleted URL ID {url_id}.[/green]")
            else:
                console.print(f"[red]No saved URL found with ID {url_id}.[/red]")

    elif target == "group":
        print_groups_table()
        group = input("Group name to delete (or press Enter to cancel): ").strip()
        if not group:
            return

        delete_urls = input("Also delete the URLs in this group? (y/N): ").strip().lower() == "y"
        affected = storage.delete_group(group, delete_urls=delete_urls)

        if affected == 0:
            console.print(f"[red]No group named '{group}' found.[/red]")
        elif delete_urls:
            console.print(f"[green]Deleted group '{group}' and {affected} URL(s).[/green]")
        else:
            console.print(f"[green]Removed group '{group}' from {affected} URL(s).[/green]")

    else:
        console.print("[red]Invalid choice. Enter 'url' or 'group'.[/red]")
        
def toggle_favorite_flow() -> None:
    mode = input("Find by 'nickname' or 'list' all URLs? [nickname]: ").strip().lower() or "nickname"

    if mode == "nickname":
        query = input("Search nickname: ").strip()
        rows = storage.search_urls(query)
        print_saved_table(rows, f"Matches for '{query}'")
    elif mode == "list":
        rows = storage.list_all_urls()
        print_saved_table(rows, "All Saved URLs")
    else:
        console.print("[red]Invalid choice. Enter 'nickname' or 'list'.[/red]")
        return

    if not rows:
        return

    raw_ids = input("Enter ID(s) to delete (comma-separated, or Enter to cancel): ").strip()
    ids = parse_ids(raw_ids)
    if not ids:
        return

    for url_id in ids:
        state = storage.toggle_favorite(url_id)
        if state is None:
            console.print(f"[red]No saved URL found with ID {url_id}.[/red]")
        else:
            status = "added to" if state else "removed from"
            console.print(f"[green]URL ID {url_id} {status} favorites.[/green]")

def list_menu_flow() -> None:
    console.print("\n[bold]List:[/bold]  [bold]1.[/bold] Saved URLs  [bold]2.[/bold] Groups  [bold]3.[/bold] Favorites  [bold]0.[/bold] Back")
    sub = input("Choose list option [1]: ").strip() or "1"

    if sub == "1":
        print_saved_table(storage.list_all_urls(), "All Saved URLs")
    elif sub == "2":
        print_groups_table()
    elif sub == "3":
        print_saved_table(storage.get_favorites(), "Favorites")
    elif sub != "0":
        console.print("[red]Invalid option.[/red]")