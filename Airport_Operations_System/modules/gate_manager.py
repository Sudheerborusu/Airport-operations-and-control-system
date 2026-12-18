# =============================================================================
# modules/gate_manager.py — Gate Allocation & Boarding Status
# =============================================================================

import logging
from typing import List, Optional

from config.config import GATES_CSV, TERMINALS, GATES_PER_TERMINAL
from models.gate import Gate
from utils.csv_handler import read_all, write_all, append_row, find_by_id
from utils.id_generator import generate_gate_id
from utils.helper import (
    console, print_success, print_error, print_warning, print_info,
    section_header, colored_status, print_table, pause, confirm_action
)
from utils.validator import validate_positive_int, prompt_choice

logger = logging.getLogger("airport")

FIELDNAMES = [
    "gate_id", "terminal", "gate_number", "status",
    "current_flight_id", "capacity", "has_jetbridge", "notes"
]

STATUS_ICON = {
    "FREE":        "[bold green]●[/bold green]",
    "OCCUPIED":    "[bold yellow]●[/bold yellow]",
    "MAINTENANCE": "[bold red]●[/bold red]",
    "CLOSED":      "[dim]●[/dim]",
}


def _load_all() -> List[Gate]:
    return [Gate.from_csv_row(r) for r in read_all(GATES_CSV)]


def _save_all(gates: List[Gate]):
    write_all(GATES_CSV, [g.to_csv_row() for g in gates], FIELDNAMES)


def _find(gate_id: str) -> Optional[Gate]:
    row = find_by_id(GATES_CSV, "gate_id", gate_id)
    return Gate.from_csv_row(row) if row else None


def _init_gates():
    """Seed gates from config if file is empty."""
    import os
    from config.config import DATA_DIR
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(GATES_CSV) or read_all(GATES_CSV) == []:
        gates = []
        for terminal in TERMINALS:
            t_code = terminal.replace("Terminal ", "")
            for num in range(1, GATES_PER_TERMINAL + 1):
                gid = f"GT-{t_code}{num}"
                gates.append(Gate(
                    gate_id     = gid,
                    terminal    = terminal,
                    gate_number = str(num),
                    status      = "FREE",
                    capacity    = 200,
                    has_jetbridge = (num <= 3),
                ))
        _save_all(gates)
        logger.info(f"Initialized {len(gates)} gates.")


# ── Visual Gate Map ────────────────────────────────────────────────────────────

def view_gate_map():
    _init_gates()
    section_header("🚪  Airport Gate Map", f"{TERMINALS[0]} & {TERMINALS[1]}")
    gates = _load_all()

    for terminal in TERMINALS:
        t_gates = [g for g in gates if g.terminal == terminal]
        console.print(f"\n  [bold magenta]{'─'*50}[/bold magenta]")
        console.print(f"  [bold white]  {terminal.upper()}[/bold white]")
        console.print(f"  [bold magenta]{'─'*50}[/bold magenta]")

        line = "  "
        for g in sorted(t_gates, key=lambda x: int(x.gate_number)):
            icon = STATUS_ICON.get(g.status, "●")
            jetbridge = "[cyan]⊏⊐[/cyan]" if g.has_jetbridge else "    "
            flight_label = f"[dim]{g.current_flight_id}[/dim]" if g.current_flight_id else ""
            console.print(
                f"  {icon} [bold]{g.gate_id:<8}[/bold] "
                f"{jetbridge}  [{g.status:<12}]  {flight_label}"
            )

    console.print(f"\n  [dim]Legend: "
                  f"[green]●[/green] FREE  "
                  f"[yellow]●[/yellow] OCCUPIED  "
                  f"[red]●[/red] MAINTENANCE  "
                  f"[dim]●[/dim] CLOSED[/dim]")
    pause()


# ── Assign Gate ───────────────────────────────────────────────────────────────

def assign_gate():
    _init_gates()
    section_header("🚪  Assign Gate to Flight")

    flight_id = input("  Flight ID: ").strip().upper()
    from modules.flight_manager import _find as find_flight
    f = find_flight(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    gates = _load_all()
    free_gates = [g for g in gates if g.status == "FREE"]

    if not free_gates:
        print_error("No free gates available!")
        pause()
        return

    console.print("\n  [bold cyan]Available Gates:[/bold cyan]")
    rows = [(g.gate_id, g.terminal, g.gate_number, str(g.capacity),
             "Yes" if g.has_jetbridge else "No")
            for g in free_gates]
    print_table("Free Gates", [
        ("Gate ID","cyan"), ("Terminal","white"), ("Number","white"),
        ("Capacity","green"), ("Jetbridge","yellow")
    ], rows)

    free_ids = [g.gate_id for g in free_gates]
    gate_id = prompt_valid(
        "\n  Gate ID: ",
        lambda v: v.upper() in free_ids,
        f"Choose from: {', '.join(free_ids)}"
    ).upper()

    # Check passenger capacity
    selected = _find(gate_id)
    if selected and f.max_capacity > selected.capacity:
        print_warning(f"Flight capacity ({f.max_capacity}) exceeds gate capacity ({selected.capacity})!")
        if not confirm_action("Proceed anyway? (y/n): "):
            pause()
            return

    # Update gate
    for g in gates:
        if g.gate_id == gate_id:
            g.status = "OCCUPIED"
            g.current_flight_id = flight_id
    _save_all(gates)

    # Update flight record
    from modules.flight_manager import _load_all as fl_load, _save_all as fl_save
    flights = fl_load()
    for flt in flights:
        if flt.flight_id == flight_id:
            flt.gate_id = gate_id
    fl_save(flights)

    logger.info(f"Gate {gate_id} assigned to flight {flight_id}")
    print_success(f"Gate {gate_id} assigned to flight {flight_id}")
    pause()


# ── Release Gate ──────────────────────────────────────────────────────────────

def release_gate(gate_id: str = None):
    """Release a gate — can be called programmatically."""
    interactive = gate_id is None
    if interactive:
        section_header("🚪  Release Gate")
        gate_id = input("  Gate ID to release: ").strip().upper()

    gates = _load_all()
    found = False
    for g in gates:
        if g.gate_id == gate_id:
            g.status = "FREE"
            g.current_flight_id = ""
            found = True
    if found:
        _save_all(gates)
        logger.info(f"Gate {gate_id} released.")
        if interactive:
            print_success(f"Gate {gate_id} is now FREE.")
    else:
        if interactive:
            print_error(f"Gate {gate_id} not found.")
    if interactive:
        pause()


# ── Update Boarding Status ────────────────────────────────────────────────────

def update_boarding_status():
    section_header("🚪  Update Boarding Status")
    flight_id = input("  Flight ID: ").strip().upper()

    from modules.flight_manager import _find as find_flight, _load_all as fl_load, _save_all as fl_save
    f = find_flight(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    console.print(f"\n  Current boarding status: {colored_status(f.boarding_status)}")
    new_status = prompt_choice(
        "\n  New boarding status: ",
        ["NOT_STARTED", "IN_PROGRESS", "COMPLETE"]
    )

    flights = fl_load()
    for flt in flights:
        if flt.flight_id == flight_id:
            flt.boarding_status = new_status
            if new_status == "COMPLETE":
                flt.status = "BOARDING"
    fl_save(flights)

    logger.info(f"Boarding status for {flight_id} → {new_status}")
    print_success(f"Boarding status updated to {new_status}")
    pause()


# ── View Gate Assignments ─────────────────────────────────────────────────────

def view_gate_assignments():
    _init_gates()
    section_header("🚪  Gate Assignments")
    gates = _load_all()
    rows = []
    for g in sorted(gates, key=lambda x: (x.terminal, int(x.gate_number))):
        rows.append((
            g.gate_id,
            g.terminal,
            g.gate_number,
            colored_status(g.status),
            g.current_flight_id or "—",
            str(g.capacity),
            "✓" if g.has_jetbridge else "✗",
        ))
    print_table("All Gates", [
        ("Gate ID","cyan"), ("Terminal","white"), ("No.","white"),
        ("Status","white"), ("Flight","yellow"), ("Capacity","green"), ("Jetbridge","cyan")
    ], rows)
    pause()


# ── Set Gate Maintenance ──────────────────────────────────────────────────────

def set_gate_maintenance():
    section_header("🔧  Set Gate Maintenance")
    gate_id = input("  Gate ID: ").strip().upper()
    gate = _find(gate_id)
    if not gate:
        print_error(f"Gate {gate_id} not found.")
        pause()
        return

    console.print(f"\n  Current status: {colored_status(gate.status)}")
    action = prompt_choice("  Action: ", ["Set to MAINTENANCE", "Set to FREE", "Set to CLOSED"], show_choices=True)

    status_map = {
        "Set to MAINTENANCE": "MAINTENANCE",
        "Set to FREE":        "FREE",
        "Set to CLOSED":      "CLOSED",
    }

    gates = _load_all()
    for g in gates:
        if g.gate_id == gate_id:
            g.status = status_map[action]
            if status_map[action] != "FREE":
                g.current_flight_id = ""
    _save_all(gates)
    print_success(f"Gate {gate_id} → {status_map[action]}")
    pause()


# ── Menu ──────────────────────────────────────────────────────────────────────

def gate_menu():
    _init_gates()
    while True:
        console.clear()
        section_header("🚪  Gate Allocation & Boarding")
        console.print("""
  [bold cyan][1][/bold cyan] View Gate Map
  [bold cyan][2][/bold cyan] View All Gate Assignments
  [bold cyan][3][/bold cyan] Assign Gate to Flight
  [bold cyan][4][/bold cyan] Release Gate
  [bold cyan][5][/bold cyan] Update Boarding Status
  [bold cyan][6][/bold cyan] Set Gate Maintenance / Close Gate
  [bold red][0][/bold red] Back to Main Menu
""")
        choice = input("  Select option: ").strip()
        if   choice == "1": view_gate_map()
        elif choice == "2": view_gate_assignments()
        elif choice == "3": assign_gate()
        elif choice == "4": release_gate()
        elif choice == "5": update_boarding_status()
        elif choice == "6": set_gate_maintenance()
        elif choice == "0": break
