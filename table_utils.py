from rich.table import Table
import storage
from rich.console import Console

console = Console()

def print_saved_table(rows: list, title: str = "Saved URLs") -> None:
    if not rows:
        console.print("[dim]No matching URLs found.[/dim]")
        return

    table = Table(title=title)
    table.add_column("ID", style="cyan", width=4)
    table.add_column("Fav", width=3)
    table.add_column("Nickname", style="bold")
    table.add_column("Group", style="magenta")
    table.add_column("URL", style="dim")

    for r in rows:
        fav = "★" if r["is_favorite"] else ""
        table.add_row(str(r["id"]), fav, r["nickname"], r["group_name"] or "-", r["url"])

    console.print(table)

def print_groups_table() -> None:
    rows = storage.get_groups_with_counts()
    if not rows:
        console.print("[dim]No groups created yet.[/dim]")
        return

    table = Table(title="Available Groups")
    table.add_column("Group", style="magenta bold")
    table.add_column("Saved URLs", style="cyan", justify="right")

    for r in rows:
        table.add_row(r["group_name"], str(r["url_count"]))

    console.print(table)

def print_history_table() -> None:
    rows = storage.get_history()
    if not rows:
        console.print("[dim]No download history yet.[/dim]")
        return

    table = Table(title="Recent Download History")
    table.add_column("When (UTC)", style="dim")
    table.add_column("Nickname", style="bold")
    table.add_column("URL", style="dim")
    table.add_column("Type")
    table.add_column("Format")
    table.add_column("Status")

    for r in rows:
        color = {"success": "green", "skipped": "yellow", "failed": "red"}.get(r["status"], "white")
        table.add_row(
            r["downloaded_at"],
            r["nickname"] or "-",
            r["url"],
            r["media_type"],
            r["output_format"],
            f"[{color}]{r['status']}[/{color}]",
        )

    console.print(table)
