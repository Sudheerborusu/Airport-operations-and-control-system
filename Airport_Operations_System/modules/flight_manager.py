# =============================================================================
# modules/flight_manager.py — Flight Scheduling & Delay Management
# =============================================================================

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from config.config import (
    FLIGHTS_CSV, DATETIME_FORMAT, FLIGHT_STATUS, DELAY_REASONS
)
from models.flight import Flight
from utils.csv_handler import (
    read_all, write_all, append_row, update_by_id, find_by_id
)
from utils.id_generator import generate_flight_id
from utils.helper import (
    console, print_success, print_error, print_warning, print_info,
    section_header, confirm_action, format_datetime, colored_status,
    print_table, pause, truncate
)
from utils.validator import (
    validate_datetime, validate_positive_int,
    prompt_valid, prompt_choice
)

logger = logging.getLogger("airport")

FIELDNAMES = [
    "flight_id", "aircraft_id", "flight_number", "airline", "origin",
    "destination", "flight_type", "scheduled_time", "actual_time",
    "delay_minutes", "delay_reason", "status", "gate_id", "runway_id",
    "passenger_count", "max_capacity", "boarding_status", "staff_assigned", "notes"
]


def _load_all() -> List[Flight]:
    return [Flight.from_csv_row(r) for r in read_all(FLIGHTS_CSV)]


def _save_all(flights: List[Flight]) -> bool:
    return write_all(FLIGHTS_CSV, [f.to_csv_row() for f in flights], FIELDNAMES)


def _find(flight_id: str) -> Optional[Flight]:
    row = find_by_id(FLIGHTS_CSV, "flight_id", flight_id)
    return Flight.from_csv_row(row) if row else None


# ── Schedule Flight ───────────────────────────────────────────────────────────

def schedule_flight():
    section_header("✈  Schedule New Flight", "Add a new flight to today's operations")

    from modules.aircraft_manager import get_available_aircraft
    available = get_available_aircraft()
    if not available:
        print_error("No aircraft available. All aircraft are busy or under maintenance.")
        pause()
        return

    # Show available aircraft
    console.print("\n  [bold cyan]Available Aircraft:[/bold cyan]")
    rows = [(a.aircraft_id, a.registration, a.aircraft_type, a.airline, str(a.capacity))
            for a in available]
    print_table("Available Aircraft", [
        ("ID","cyan"), ("Reg","white"), ("Type","white"), ("Airline","white"), ("Capacity","green")
    ], rows)

    aircraft_ids = [a.aircraft_id for a in available]
    aircraft_id = prompt_valid(
        "\n  Aircraft ID: ",
        lambda v: v in aircraft_ids,
        f"Invalid aircraft ID. Choose from: {', '.join(aircraft_ids)}"
    )

    flight_number = input("  Flight Number (e.g. SK-201): ").strip().upper()
    airline = input("  Airline Name: ").strip()

    console.print("\n  [bold cyan]Flight Type:[/bold cyan]")
    flight_type = prompt_choice("  Select [1]Departure [2]Arrival: ", ["DEPARTURE", "ARRIVAL"], show_choices=False)

    origin      = input("  Origin IATA Code (e.g. DEL): ").strip().upper()
    destination = input("  Destination IATA Code (e.g. BOM): ").strip().upper()

    scheduled_time = prompt_valid(
        "  Scheduled Time (YYYY-MM-DD HH:MM): ",
        validate_datetime,
        "Invalid format. Use YYYY-MM-DD HH:MM"
    )
    max_cap = prompt_valid(
        "  Max Passenger Capacity: ",
        validate_positive_int,
        "Enter a valid positive number"
    )

    fid = generate_flight_id()
    flight = Flight(
        flight_id       = fid,
        aircraft_id     = aircraft_id,
        flight_number   = flight_number,
        airline         = airline,
        origin          = origin,
        destination     = destination,
        flight_type     = flight_type,
        scheduled_time  = scheduled_time,
        max_capacity    = int(max_cap),
        status          = "SCHEDULED",
    )

    append_row(FLIGHTS_CSV, flight.to_csv_row(), FIELDNAMES)
    logger.info(f"Scheduled flight {fid} ({flight_number}) {origin}→{destination} at {scheduled_time}")
    print_success(f"Flight {fid} ({flight_number}) scheduled successfully!")
    pause()


# ── View All Flights ──────────────────────────────────────────────────────────

def view_all_flights():
    section_header("✈  All Scheduled Flights")
    flights = _load_all()
    if not flights:
        print_info("No flights scheduled yet.")
        pause()
        return

    rows = []
    for f in sorted(flights, key=lambda x: x.scheduled_time):
        delay = f"+{f.delay_minutes}m" if f.delay_minutes > 0 else "—"
        rows.append((
            f.flight_id,
            f.flight_number or "—",
            f"{f.origin}→{f.destination}",
            f.flight_type[:3],
            format_datetime(f.scheduled_time),
            colored_status(f.status),
            f.gate_id or "—",
            f.runway_id or "—",
            str(f.passenger_count),
            delay,
        ))

    print_table("All Flights", [
        ("ID","cyan"), ("Flight#","white"), ("Route","white"),
        ("Type","dim"), ("Scheduled","white"), ("Status","white"),
        ("Gate","yellow"), ("Runway","yellow"), ("Pax","green"), ("Delay","orange3")
    ], rows)
    pause()


# ── View Flight Detail ────────────────────────────────────────────────────────

def view_flight_detail():
    section_header("✈  Flight Detail")
    flight_id = input("  Enter Flight ID: ").strip().upper()
    f = _find(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    from rich.table import Table
    from rich import box

    table = Table(box=box.SIMPLE, show_header=False, border_style="cyan")
    table.add_column("Field", style="bold cyan", width=22)
    table.add_column("Value", style="white")

    table.add_row("Flight ID",       f.flight_id)
    table.add_row("Flight Number",   f.flight_number or "—")
    table.add_row("Airline",         f.airline or "—")
    table.add_row("Aircraft ID",     f.aircraft_id)
    table.add_row("Route",           f"{f.origin} → {f.destination}")
    table.add_row("Type",            f.flight_type)
    table.add_row("Status",          colored_status(f.status))
    table.add_row("Scheduled Time",  format_datetime(f.scheduled_time))
    table.add_row("Actual Time",     format_datetime(f.actual_time) if f.actual_time else "—")
    table.add_row("Delay",           f"+{f.delay_minutes} min" if f.delay_minutes else "None")
    table.add_row("Delay Reason",    f.delay_reason or "—")
    table.add_row("Gate",            f.gate_id or "—")
    table.add_row("Runway",          f.runway_id or "—")
    table.add_row("Passengers",      f"{f.passenger_count} / {f.max_capacity} ({f.occupancy_pct}%)")
    table.add_row("Boarding Status", colored_status(f.boarding_status))
    table.add_row("Staff Assigned",  ", ".join(f.staff_assigned) if f.staff_assigned else "—")
    table.add_row("Notes",           f.notes or "—")

    console.print(table)
    pause()


# ── Update Flight Status ──────────────────────────────────────────────────────

def update_flight_status():
    section_header("✈  Update Flight Status")
    flight_id = input("  Enter Flight ID: ").strip().upper()
    f = _find(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    console.print(f"\n  Current status: {colored_status(f.status)}")
    statuses = list(FLIGHT_STATUS.values())
    new_status = prompt_choice("\n  Select new status: ", statuses)
    f.status = new_status

    flights = _load_all()
    for i, fl in enumerate(flights):
        if fl.flight_id == f.flight_id:
            flights[i] = f
            break
    _save_all(flights)
    logger.info(f"Flight {flight_id} status updated to {new_status}")
    print_success(f"Status updated to {new_status}")
    pause()


# ── Record Delay ──────────────────────────────────────────────────────────────

def record_delay():
    section_header("⏰  Record Flight Delay")
    flight_id = input("  Enter Flight ID: ").strip().upper()
    f = _find(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    console.print(f"\n  Flight: [bold]{f.flight_number}[/bold] {f.origin}→{f.destination}")
    console.print(f"  Scheduled: {format_datetime(f.scheduled_time)}")

    delay_mins = prompt_valid(
        "  Delay duration (minutes): ",
        validate_positive_int,
        "Enter a valid positive number"
    )
    delay_mins = int(delay_mins)

    console.print("\n  [bold cyan]Delay Reason:[/bold cyan]")
    reason = prompt_choice("  Select reason: ", DELAY_REASONS)

    # Calculate actual time
    try:
        sched_dt = datetime.strptime(f.scheduled_time, DATETIME_FORMAT)
        actual_dt = sched_dt + timedelta(minutes=delay_mins)
        f.actual_time = actual_dt.strftime(DATETIME_FORMAT)
    except Exception:
        f.actual_time = ""

    f.delay_minutes = delay_mins
    f.delay_reason  = reason
    f.status        = "DELAYED"

    flights = _load_all()
    for i, fl in enumerate(flights):
        if fl.flight_id == f.flight_id:
            flights[i] = f
            break
    _save_all(flights)

    # Cascade warning: check if aircraft is scheduled for another flight soon
    _check_cascade_delay(f.aircraft_id, f.actual_time, f.flight_id)

    logger.info(f"Delay recorded for {flight_id}: +{delay_mins}min. Reason: {reason}")
    print_success(f"Delay of {delay_mins} minutes recorded. Reason: {reason}")
    pause()


def _check_cascade_delay(aircraft_id: str, delayed_until: str, skip_id: str):
    """Warn if this aircraft has another flight scheduled soon after the delay."""
    flights = _load_all()
    try:
        delayed_dt = datetime.strptime(delayed_until, DATETIME_FORMAT)
    except Exception:
        return

    for f in flights:
        if f.aircraft_id != aircraft_id or f.flight_id == skip_id:
            continue
        if f.status in ("CANCELLED", "DEPARTED", "ARRIVED"):
            continue
        try:
            next_dt = datetime.strptime(f.scheduled_time, DATETIME_FORMAT)
            gap = (next_dt - delayed_dt).total_seconds() / 60
            if 0 < gap < 90:
                print_warning(
                    f"CASCADE ALERT: Aircraft {aircraft_id} is scheduled for "
                    f"flight {f.flight_id} ({f.flight_number}) in {int(gap)} minutes!"
                )
        except Exception:
            pass


# ── View Delayed Flights ──────────────────────────────────────────────────────

def view_delayed_flights():
    section_header("⏰  Delayed Flights")
    flights = [f for f in _load_all() if f.status == "DELAYED" or f.delay_minutes > 0]
    if not flights:
        print_info("No delayed flights at this time. ✅")
        pause()
        return

    rows = [(
        f.flight_id, f.flight_number or "—",
        f"{f.origin}→{f.destination}",
        format_datetime(f.scheduled_time),
        f"+{f.delay_minutes} min",
        f.delay_reason or "—",
    ) for f in flights]

    print_table("Delayed Flights", [
        ("ID","cyan"), ("Flight#","white"), ("Route","white"),
        ("Scheduled","white"), ("Delay","orange3"), ("Reason","red")
    ], rows)
    pause()


# ── Cancel Flight ─────────────────────────────────────────────────────────────

def cancel_flight():
    section_header("✈  Cancel Flight")
    flight_id = input("  Enter Flight ID to cancel: ").strip().upper()
    f = _find(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    console.print(f"\n  [bold red]You are about to cancel:[/bold red] {f.flight_number} {f.origin}→{f.destination}")
    if not confirm_action():
        print_info("Cancellation aborted.")
        pause()
        return

    f.status = "CANCELLED"

    # Release gate
    if f.gate_id:
        from modules.gate_manager import release_gate
        release_gate(f.gate_id)

    flights = _load_all()
    for i, fl in enumerate(flights):
        if fl.flight_id == f.flight_id:
            flights[i] = f
            break
    _save_all(flights)
    logger.info(f"Flight {flight_id} cancelled.")
    print_success(f"Flight {flight_id} has been cancelled.")
    pause()


# ── Update Passenger Count ────────────────────────────────────────────────────

def update_passenger_count():
    section_header("✈  Update Passenger Count")
    flight_id = input("  Enter Flight ID: ").strip().upper()
    f = _find(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    console.print(f"  Current count: [bold]{f.passenger_count}[/bold] / {f.max_capacity}")
    count = prompt_valid(
        "  New passenger count: ",
        validate_positive_int,
        "Enter a valid number"
    )
    count = int(count)
    if count > f.max_capacity:
        print_warning(f"Count {count} exceeds capacity {f.max_capacity}!")
        if not confirm_action("Proceed anyway? (y/n): "):
            pause()
            return

    f.passenger_count = count
    flights = _load_all()
    for i, fl in enumerate(flights):
        if fl.flight_id == f.flight_id:
            flights[i] = f
            break
    _save_all(flights)
    print_success(f"Passenger count updated to {count} ({f.occupancy_pct}% occupancy)")
    pause()


# ── Search Flights ────────────────────────────────────────────────────────────

def search_flights():
    section_header("🔍  Search Flights")
    console.print("  [1] By Route   [2] By Date   [3] By Aircraft   [4] By Status")
    choice = input("  Select: ").strip()

    flights = _load_all()
    results = []

    if choice == "1":
        origin = input("  Origin (leave blank to skip): ").strip().upper()
        dest   = input("  Destination (leave blank to skip): ").strip().upper()
        results = [f for f in flights
                   if (not origin or f.origin == origin) and
                      (not dest   or f.destination == dest)]

    elif choice == "2":
        date_str = input("  Date (YYYY-MM-DD): ").strip()
        results = [f for f in flights if f.scheduled_time.startswith(date_str)]

    elif choice == "3":
        ac_id = input("  Aircraft ID: ").strip().upper()
        results = [f for f in flights if f.aircraft_id == ac_id]

    elif choice == "4":
        from config.config import FLIGHT_STATUS
        statuses = list(FLIGHT_STATUS.values())
        status = prompt_choice("  Select status: ", statuses)
        results = [f for f in flights if f.status == status]

    if not results:
        print_info("No matching flights found.")
        pause()
        return

    rows = [(f.flight_id, f.flight_number or "—", f"{f.origin}→{f.destination}",
             format_datetime(f.scheduled_time), colored_status(f.status),
             f.gate_id or "—", str(f.passenger_count))
            for f in results]

    print_table(f"Search Results ({len(results)} found)", [
        ("ID","cyan"), ("Flight#","white"), ("Route","white"),
        ("Scheduled","white"), ("Status","white"), ("Gate","yellow"), ("Pax","green")
    ], rows)
    pause()


# ── Menu Handler ──────────────────────────────────────────────────────────────

def flight_menu():
    while True:
        console.clear()
        section_header("✈  Flight Scheduling & Management")
        console.print("""
  [bold cyan][1][/bold cyan] Schedule New Flight
  [bold cyan][2][/bold cyan] View All Flights
  [bold cyan][3][/bold cyan] View Flight Detail
  [bold cyan][4][/bold cyan] Update Flight Status
  [bold cyan][5][/bold cyan] Record Delay
  [bold cyan][6][/bold cyan] View Delayed Flights
  [bold cyan][7][/bold cyan] Cancel Flight
  [bold cyan][8][/bold cyan] Update Passenger Count
  [bold cyan][9][/bold cyan] Search Flights
  [bold red][0][/bold red] Back to Main Menu
""")
        choice = input("  Select option: ").strip()
        if   choice == "1": schedule_flight()
        elif choice == "2": view_all_flights()
        elif choice == "3": view_flight_detail()
        elif choice == "4": update_flight_status()
        elif choice == "5": record_delay()
        elif choice == "6": view_delayed_flights()
        elif choice == "7": cancel_flight()
        elif choice == "8": update_passenger_count()
        elif choice == "9": search_flights()
        elif choice == "0": break
