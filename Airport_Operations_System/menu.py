# =============================================================================
# menu.py — Main Interactive Menu System
# =============================================================================

import sys
from rich.panel import Panel
from rich.text import Text
from rich import box
from rich.table import Table

from utils.helper import console, section_header, print_info, pause
from config.config import AIRPORT_NAME, AIRPORT_CODE, SYSTEM_VERSION
from datetime import datetime


def _status_bar():
    """Real-time status bar showing aircraft/gate counts."""
    try:
        from modules.aircraft_manager import _load_all as load_ac
        from modules.gate_manager import _load_all as load_gates, _init_gates
        from modules.flight_manager import _load_all as load_flights

        _init_gates()
        aircraft = load_ac()
        gates    = load_gates()
        flights  = load_flights()
        today    = datetime.now().strftime("%Y-%m-%d")

        total_ac   = len(aircraft)
        avail_ac   = sum(1 for a in aircraft if a.status == "AVAILABLE")
        aog_ac     = sum(1 for a in aircraft if a.status == "AOG")
        free_gates = sum(1 for g in gates if g.status == "FREE")
        today_fl   = [f for f in flights if f.scheduled_time.startswith(today)]
        delayed_fl = sum(1 for f in today_fl if f.delay_minutes > 0)

        table = Table(box=box.SIMPLE, show_header=False, border_style="dim cyan", expand=True)
        table.add_column("", style="dim")
        table.add_column("", style="dim")
        table.add_column("", style="dim")
        table.add_column("", style="dim")
        table.add_column("", style="dim")

        table.add_row(
            f"[dim]🛩  Aircraft:[/dim] [cyan]{avail_ac}/{total_ac}[/cyan]",
            f"[dim]🚪 Free Gates:[/dim] [green]{free_gates}/{len(gates)}[/green]",
            f"[dim]✈  Today's Flights:[/dim] [white]{len(today_fl)}[/white]",
            f"[dim]⏰ Delayed:[/dim] [orange3]{delayed_fl}[/orange3]",
            f"[dim]🔴 AOG:[/dim] [red]{aog_ac}[/red]",
        )
        console.print(table)
    except Exception:
        pass


def print_main_menu():
    """Print the main airport operations dashboard."""
    console.clear()

    now = datetime.now().strftime("%A, %d %B %Y  —  %H:%M")

    # ── Header Banner ─────────────────────────────────────────────────────────
    header_text = Text(justify="center")
    header_text.append("\n")
    header_text.append("  ✈   AIRPORT OPERATIONS CONTROL SYSTEM   ✈\n", style="bold white")
    header_text.append(f"  {AIRPORT_NAME}  ({AIRPORT_CODE})\n", style="bold cyan")
    header_text.append(f"  {now}\n", style="dim white")
    header_text.append(f"  System Version {SYSTEM_VERSION}\n", style="dim")

    console.print(Panel(
        header_text,
        border_style="cyan",
        box=box.DOUBLE,
        padding=(0, 4),
    ))

    # ── Live Status Bar ────────────────────────────────────────────────────────
    _status_bar()

    # ── Menu Options ──────────────────────────────────────────────────────────
    console.print("""
  [bold cyan]╔══════════════════════════════════════════════╗[/bold cyan]
  [bold cyan]║[/bold cyan]          OPERATIONS MODULES                [bold cyan]║[/bold cyan]
  [bold cyan]╠══════════════════════════════════════════════╣[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][1][/bold white] ✈   Flight Scheduling & Management    [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][2][/bold white] 🚪  Gate Allocation & Boarding         [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][3][/bold white] 🛩   Aircraft & Runway Management      [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][4][/bold white] ⛽  Fuel Management                    [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][5][/bold white] 👷  Ground Staff Management            [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][6][/bold white] 🔧  Aircraft Maintenance               [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][7][/bold white] ⏰  Delay Management                   [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][8][/bold white] 📊  Daily Analytics & Reports          [bold cyan]║[/bold cyan]
  [bold cyan]╠══════════════════════════════════════════════╣[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold white][9][/bold white] 🔄  Load Sample Data                   [bold cyan]║[/bold cyan]
  [bold cyan]║[/bold cyan]  [bold red][0][/bold red] 🚪  Exit System                        [bold cyan]║[/bold cyan]
  [bold cyan]╚══════════════════════════════════════════════╝[/bold cyan]
""")


def run_menu():
    """Main application loop."""
    from modules.flight_manager  import flight_menu
    from modules.gate_manager    import gate_menu
    from modules.aircraft_manager import aircraft_menu
    from modules.fuel_manager    import fuel_menu
    from modules.staff_manager   import staff_menu
    from modules.maintenance_manager import maintenance_menu
    from modules.report_manager  import report_menu
    from modules.flight_manager  import view_delayed_flights

    while True:
        print_main_menu()
        choice = input("  Enter selection: ").strip()

        if   choice == "1": flight_menu()
        elif choice == "2": gate_menu()
        elif choice == "3": aircraft_menu()
        elif choice == "4": fuel_menu()
        elif choice == "5": staff_menu()
        elif choice == "6": maintenance_menu()
        elif choice == "7":
            # Delay management — quick access submenu
            from modules.flight_manager import record_delay, view_delayed_flights
            console.clear()
            section_header("⏰  Delay Management")
            console.print("""
  [bold cyan][1][/bold cyan] Record New Delay
  [bold cyan][2][/bold cyan] View All Delayed Flights
  [bold red][0][/bold red] Back
""")
            sub = input("  Select: ").strip()
            if   sub == "1": record_delay()
            elif sub == "2": view_delayed_flights()

        elif choice == "8": report_menu()
        elif choice == "9":
            from data.seed import seed_all
            seed_all()
        elif choice == "0":
            console.print("\n  [bold cyan]✈  Thank you for using Airport OCS. Safe flights![/bold cyan]\n")
            sys.exit(0)
