# =============================================================================
# utils/helper.py — Display Helpers & Formatters
# =============================================================================

from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box
from config.config import DATETIME_FORMAT

console = Console(legacy_windows=False, highlight=False)


# ── Status Color Mapping ──────────────────────────────────────────────────────

STATUS_COLORS = {
    # Flight status
    "SCHEDULED":    "cyan",
    "BOARDING":     "yellow",
    "DEPARTED":     "green",
    "ARRIVED":      "green",
    "DELAYED":      "orange3",
    "CANCELLED":    "red",
    "ON HOLD":      "magenta",
    # Gate status
    "FREE":         "green",
    "OCCUPIED":     "yellow",
    "MAINTENANCE":  "red",
    "CLOSED":       "dim white",
    # Aircraft status
    "AVAILABLE":    "green",
    "IN_FLIGHT":    "cyan",
    "AOG":          "bold red",
    # Staff status
    "ASSIGNED":     "yellow",
    "OFF_DUTY":     "dim white",
    "ON_LEAVE":     "magenta",
    # Maintenance
    "IN_PROGRESS":  "yellow",
    "COMPLETED":    "green",
    # Boarding
    "NOT_STARTED":  "dim white",
    "IN_PROGRESS":  "yellow",
    "COMPLETE":     "green",
}

ICONS = {
    "flight":       "✈",
    "gate":         "🚪",
    "runway":       "🛬",
    "fuel":         "⛽",
    "staff":        "👷",
    "maintenance":  "🔧",
    "delay":        "⏰",
    "report":       "📊",
    "aircraft":     "🛩",
    "success":      "✅",
    "error":        "❌",
    "warning":      "⚠️",
    "info":         "ℹ️",
}


def colored_status(status: str) -> Text:
    """Return a Rich Text object with appropriate color for status."""
    color = STATUS_COLORS.get(status.upper(), "white")
    return Text(status, style=color)


def print_success(msg: str):
    console.print(f"  [bold green]✅ {msg}[/bold green]")


def print_error(msg: str):
    console.print(f"  [bold red]❌ {msg}[/bold red]")


def print_warning(msg: str):
    console.print(f"  [bold orange3]⚠  {msg}[/bold orange3]")


def print_info(msg: str):
    console.print(f"  [bold cyan]ℹ  {msg}[/bold cyan]")


def section_header(title: str, subtitle: str = ""):
    """Print a stylish section header."""
    content = f"[bold white]{title}[/bold white]"
    if subtitle:
        content += f"\n[dim]{subtitle}[/dim]"
    console.print(Panel(content, border_style="cyan", padding=(0, 2)))


def confirm_action(prompt: str = "Confirm? (y/n): ") -> bool:
    """Ask user to confirm an action."""
    resp = input(f"\n  {prompt}").strip().lower()
    return resp in ("y", "yes")


def format_datetime(dt_str: str) -> str:
    """Format datetime string for display."""
    if not dt_str:
        return "—"
    try:
        dt = datetime.strptime(dt_str, DATETIME_FORMAT)
        return dt.strftime("%d %b %Y  %H:%M")
    except Exception:
        return dt_str


def format_fuel(liters: float) -> str:
    return f"{liters:,.0f} L"


def format_currency(amount: float) -> str:
    return f"₹{amount:,.2f}"


def truncate(text: str, max_len: int = 20) -> str:
    if len(text) > max_len:
        return text[:max_len - 1] + "…"
    return text


def pause():
    """Wait for user to press Enter."""
    input("\n  Press Enter to continue...")


def make_table(title: str, columns: list, rows: list) -> Table:
    """
    Build a Rich table.
    columns: list of (header, style) tuples
    rows: list of lists/tuples
    """
    table = Table(
        title=f"[bold cyan]{title}[/bold cyan]",
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold magenta",
        show_lines=True,
    )
    for header, style in columns:
        table.add_column(header, style=style, no_wrap=False)

    for row in rows:
        str_row = []
        for cell in row:
            if isinstance(cell, Text):
                str_row.append(cell)
            else:
                str_row.append(str(cell) if cell is not None else "—")
        table.add_row(*str_row)

    return table


def print_table(title: str, columns: list, rows: list):
    """Print a Rich table to console."""
    if not rows:
        print_info(f"No records found for: {title}")
        return
    table = make_table(title, columns, rows)
    console.print(table)


def fuel_bar(pct: float, width: int = 20) -> str:
    """ASCII fuel bar: ████████░░░░ 78%"""
    filled = int((pct / 100) * width)
    bar = "█" * filled + "░" * (width - filled)
    color = "green" if pct > 40 else ("yellow" if pct > 20 else "red")
    return f"[{color}]{bar}[/{color}] {pct:.1f}%"
