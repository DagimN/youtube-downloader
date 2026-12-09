from pathlib import Path
from rich.console import Console

console = Console()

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

def parse_ids(raw_input: str) -> list[int]:
    if not raw_input.strip():
        return []

    ids: list[int] = []
    for part in raw_input.split(","):
        token = part.strip()
        if not token:
            continue
        if not token.isdigit():
            console.print(f"[red]Invalid ID '{token}'. Enter numbers separated by commas.[/red]")
            return []
        ids.append(int(token))

    return list(dict.fromkeys(ids))  # deduplicate while preserving order

    