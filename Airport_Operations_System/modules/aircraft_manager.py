# =============================================================================
# modules/aircraft_manager.py — Aircraft Registry & Runway Management
# =============================================================================

import logging
from typing import List, Optional
from datetime import datetime, timedelta

from config.config import (
    AIRCRAFT_CSV, RUNWAYS_CSV, RUNWAYS, AIRCRAFT_TYPES,
    DATETIME_FORMAT, RUNWAY_MIN_GAP_MINUTES
)
from models.aircraft import Aircraft
from utils.csv_handler import read_all, write_all, append_row, find_by_id
from utils.id_generator import generate_aircraft_id
from utils.helper import (
    console, print_success, print_error, print_warning, print_info,
    section_header, confirm_action, colored_status, print_table,
    pause, fuel_bar, format_datetime
)
from utils.validator import (
    validate_positive_int, validate_positive_float,
    validate_registration, prompt_valid, prompt_choice
)

logger = logging.getLogger("airport")

FIELDNAMES = [
    "aircraft_id", "registration", "aircraft_type", "airline", "capacity",
    "fuel_capacity_liters", "current_fuel_liters", "status", "location",
    "last_maintenance", "total_flight_hours", "notes"
]

RUNWAY_FIELDNAMES = [
    "runway_id", "name", "length_m", "surface", "status", "current_flight_id",
    "last_used_time"
]


# ── Runway helpers ────────────────────────────────────────────────────────────

def _init_runways():
    """Seed runways from config if CSV is empty."""
    import os
    from config.config import RUNWAYS_CSV, DATA_DIR
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(RUNWAYS_CSV):
        rows = []
        for r in RUNWAYS:
            rows.append({
                "runway_id":        r["id"],
                "name":             r["name"],
                "length_m":         r["length_m"],
                "surface":          r["surface"],
                "status":           "FREE",
                "current_flight_id": "",
                "last_used_time":   "",
            })
        write_all(RUNWAYS_CSV, rows, RUNWAY_FIELDNAMES)


def _load_runways() -> List[dict]:
    _init_runways()
    return read_all(RUNWAYS_CSV)


def _save_runways(runways: List[dict]):
    write_all(RUNWAYS_CSV, runways, RUNWAY_FIELDNAMES)


# ── Aircraft helpers ──────────────────────────────────────────────────────────

def _load_all() -> List[Aircraft]:
    return [Aircraft.from_csv_row(r) for r in read_all(AIRCRAFT_CSV)]


def _save_all(aircraft: List[Aircraft]):
    write_all(AIRCRAFT_CSV, [a.to_csv_row() for a in aircraft], FIELDNAMES)


def _find(aircraft_id: str) -> Optional[Aircraft]:
    row = find_by_id(AIRCRAFT_CSV, "aircraft_id", aircraft_id)
    return Aircraft.from_csv_row(row) if row else None


def get_available_aircraft() -> List[Aircraft]:
    return [a for a in _load_all() if a.status == "AVAILABLE"]


# ── Register Aircraft ─────────────────────────────────────────────────────────

def register_aircraft():
    section_header("🛩  Register New Aircraft")

    registration = prompt_valid(
        "  Registration (e.g. VT-ANA): ",
        lambda v: len(v.strip()) >= 3,
        "Enter a valid registration number"
    ).upper()

    console.print("\n  [bold cyan]Aircraft Type:[/bold cyan]")
    aircraft_type = prompt_choice("  Select type: ", AIRCRAFT_TYPES)

    airline  = input("  Airline Name: ").strip()
    capacity = prompt_valid("  Passenger capacity: ", validate_positive_int, "Enter valid number")
    fuel_cap = prompt_valid("  Fuel capacity (liters): ", validate_positive_float, "Enter valid number")
    curr_fuel= prompt_valid("  Current fuel level (liters): ", validate_positive_float, "Enter valid number")

    aid = generate_aircraft_id()
    aircraft = Aircraft(
        aircraft_id           = aid,
        registration          = registration,
        aircraft_type         = aircraft_type,
        airline               = airline,
        capacity              = int(capacity),
        fuel_capacity_liters  = float(fuel_cap),
        current_fuel_liters   = float(curr_fuel),
        status                = "AVAILABLE",
    )
    append_row(AIRCRAFT_CSV, aircraft.to_csv_row(), FIELDNAMES)
    logger.info(f"Aircraft {aid} ({registration}) registered.")
    print_success(f"Aircraft {aid} ({registration}) registered successfully!")
    pause()


# ── View All Aircraft ─────────────────────────────────────────────────────────

def view_all_aircraft():
    section_header("🛩  Aircraft Registry")
    aircraft_list = _load_all()
    if not aircraft_list:
        print_info("No aircraft registered yet.")
        pause()
        return

    rows = []
    for a in aircraft_list:
        rows.append((
            a.aircraft_id,
            a.registration,
            a.aircraft_type,
            a.airline,
            str(a.capacity),
            colored_status(a.status),
            a.location or "—",
            fuel_bar(a.fuel_pct, 12),
            a.last_maintenance or "—",
        ))

    print_table("Aircraft Registry", [
        ("ID","cyan"), ("Reg","white"), ("Type","white"), ("Airline","white"),
        ("Cap","green"), ("Status","white"), ("Location","yellow"),
        ("Fuel","white"), ("Last Maint.","dim")
    ], rows)
    pause()


# ── Update Aircraft Status ────────────────────────────────────────────────────

def update_aircraft_status():
    section_header("🛩  Update Aircraft Status")
    aid = input("  Aircraft ID: ").strip().upper()
    a = _find(aid)
    if not a:
        print_error(f"Aircraft {aid} not found.")
        pause()
        return

    console.print(f"\n  Current: {colored_status(a.status)} @ {a.location}")
    new_status = prompt_choice("  New status: ", ["AVAILABLE", "IN_FLIGHT", "MAINTENANCE", "AOG"])
    a.status = new_status
    if new_status == "AOG":
        print_warning("Aircraft marked AOG — it will be excluded from scheduling!")

    aircraft_list = _load_all()
    for i, ac in enumerate(aircraft_list):
        if ac.aircraft_id == aid:
            aircraft_list[i] = a
            break
    _save_all(aircraft_list)
    logger.info(f"Aircraft {aid} status → {new_status}")
    print_success(f"Aircraft {aid} status updated to {new_status}")
    pause()


# ── Runway Management ─────────────────────────────────────────────────────────

def view_runways():
    section_header("🛬  Runway Status")
    runways = _load_runways()
    rows = [(
        r["runway_id"], r["name"], r["length_m"], r["surface"],
        colored_status(r["status"]),
        r.get("current_flight_id") or "—",
        format_datetime(r.get("last_used_time", "")) if r.get("last_used_time") else "—",
    ) for r in runways]

    print_table("Runway Status", [
        ("ID","cyan"), ("Name","white"), ("Length (m)","green"),
        ("Surface","dim"), ("Status","white"), ("Current Flight","yellow"),
        ("Last Used","dim")
    ], rows)
    pause()


def assign_runway():
    section_header("🛬  Assign Runway to Flight")
    flight_id = input("  Flight ID: ").strip().upper()

    # Verify flight exists
    from modules.flight_manager import _find as find_flight
    f = find_flight(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    runways = _load_runways()
    free = [r for r in runways if r["status"] == "FREE"]
    if not free:
        print_error("All runways are currently occupied!")
        pause()
        return

    console.print("\n  [bold cyan]Free Runways:[/bold cyan]")
    for r in free:
        console.print(f"  [{r['runway_id']}] {r['name']} — {r['length_m']}m {r['surface']}")

    rw_ids = [r["runway_id"] for r in free]
    rw_id = prompt_valid(
        "  Runway ID: ",
        lambda v: v.upper() in rw_ids,
        f"Choose from: {', '.join(rw_ids)}"
    ).upper()

    # Update runway
    for r in runways:
        if r["runway_id"] == rw_id:
            r["status"] = "OCCUPIED"
            r["current_flight_id"] = flight_id
            r["last_used_time"] = datetime.now().strftime(DATETIME_FORMAT)
    _save_runways(runways)

    # Update flight
    from utils.csv_handler import update_by_id
    from modules.flight_manager import FIELDNAMES as FL_FIELDS, _load_all as fl_load, _save_all as fl_save
    from config.config import FLIGHTS_CSV
    flights = fl_load()
    for flt in flights:
        if flt.flight_id == flight_id:
            flt.runway_id = rw_id
    fl_save(flights)

    logger.info(f"Runway {rw_id} assigned to flight {flight_id}")
    print_success(f"Runway {rw_id} assigned to flight {flight_id}")
    pause()


def release_runway(runway_id: str = None):
    """Release a runway (called programmatically or from menu)."""
    if not runway_id:
        section_header("🛬  Release Runway")
        runway_id = input("  Runway ID to release: ").strip().upper()

    runways = _load_runways()
    found = False
    for r in runways:
        if r["runway_id"] == runway_id:
            r["status"] = "FREE"
            r["current_flight_id"] = ""
            found = True
    if found:
        _save_runways(runways)
        logger.info(f"Runway {runway_id} released.")
        print_success(f"Runway {runway_id} is now FREE.")
    else:
        print_error(f"Runway {runway_id} not found.")

    if not runway_id:
        pause()


# ── Menu ──────────────────────────────────────────────────────────────────────

def aircraft_menu():
    while True:
        console.clear()
        section_header("🛩  Aircraft & Runway Management")
        console.print("""
  [bold cyan][1][/bold cyan] Register New Aircraft
  [bold cyan][2][/bold cyan] View All Aircraft
  [bold cyan][3][/bold cyan] Update Aircraft Status
  [bold cyan][4][/bold cyan] View Runway Status
  [bold cyan][5][/bold cyan] Assign Runway to Flight
  [bold cyan][6][/bold cyan] Release Runway
  [bold red][0][/bold red] Back to Main Menu
""")
        choice = input("  Select option: ").strip()
        if   choice == "1": register_aircraft()
        elif choice == "2": view_all_aircraft()
        elif choice == "3": update_aircraft_status()
        elif choice == "4": view_runways()
        elif choice == "5": assign_runway()
        elif choice == "6": release_runway()
        elif choice == "0": break
