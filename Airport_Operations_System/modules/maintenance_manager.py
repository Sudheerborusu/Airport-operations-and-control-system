# =============================================================================
# modules/maintenance_manager.py — Aircraft Maintenance Logs
# =============================================================================

import logging
from datetime import datetime
from typing import List, Optional

from config.config import (
    MAINTENANCE_CSV, MAINTENANCE_TYPES,
    MAINTENANCE_DUE_AFTER_HOURS, DATETIME_FORMAT
)
from models.maintenance import MaintenanceLog
from utils.csv_handler import read_all, write_all, append_row, find_by_id
from utils.id_generator import generate_maintenance_id
from utils.helper import (
    console, print_success, print_error, print_warning, print_info,
    section_header, colored_status, format_datetime, format_currency,
    print_table, pause, confirm_action
)
from utils.validator import validate_positive_float, prompt_valid, prompt_choice

logger = logging.getLogger("airport")

FIELDNAMES = [
    "log_id", "aircraft_id", "maintenance_type", "technician_id",
    "start_time", "end_time", "description", "parts_replaced",
    "status", "cost", "notes"
]


def _load_all() -> List[MaintenanceLog]:
    return [MaintenanceLog.from_csv_row(r) for r in read_all(MAINTENANCE_CSV)]


def _save_all(logs: List[MaintenanceLog]):
    write_all(MAINTENANCE_CSV, [m.to_csv_row() for m in logs], FIELDNAMES)


def _find(log_id: str) -> Optional[MaintenanceLog]:
    row = find_by_id(MAINTENANCE_CSV, "log_id", log_id)
    return MaintenanceLog.from_csv_row(row) if row else None


# ── Log Maintenance ────────────────────────────────────────────────────────────

def log_maintenance():
    section_header("🔧  Log Aircraft Maintenance")

    from modules.aircraft_manager import _load_all as load_aircraft
    aircraft_list = load_aircraft()
    if not aircraft_list:
        print_error("No aircraft registered.")
        pause()
        return

    rows = [(a.aircraft_id, a.registration, a.aircraft_type, colored_status(a.status))
            for a in aircraft_list]
    print_table("Aircraft", [
        ("ID","cyan"), ("Reg","white"), ("Type","white"), ("Status","white")
    ], rows)

    ac_ids = [a.aircraft_id for a in aircraft_list]
    aircraft_id = prompt_valid(
        "\n  Aircraft ID: ",
        lambda v: v.upper() in ac_ids,
        f"Choose from: {', '.join(ac_ids)}"
    ).upper()

    console.print("\n  [bold cyan]Maintenance Type:[/bold cyan]")
    m_type = prompt_choice("  Select: ", MAINTENANCE_TYPES)

    tech_id     = input("  Technician Staff ID: ").strip().upper()
    description = input("  Description: ").strip()
    parts       = input("  Parts replaced (comma-separated, or leave blank): ").strip()
    cost_inp    = input("  Estimated cost (₹) [0 if unknown]: ").strip()
    cost        = float(cost_inp) if cost_inp else 0.0

    now    = datetime.now().strftime(DATETIME_FORMAT)
    log_id = generate_maintenance_id()
    log    = MaintenanceLog(
        log_id           = log_id,
        aircraft_id      = aircraft_id,
        maintenance_type = m_type,
        technician_id    = tech_id,
        start_time       = now,
        description      = description,
        parts_replaced   = parts,
        status           = "IN_PROGRESS",
        cost             = cost,
    )
    append_row(MAINTENANCE_CSV, log.to_csv_row(), FIELDNAMES)

    # If AOG — update aircraft status
    if m_type == "AOG":
        from modules.aircraft_manager import _save_all as save_aircraft
        for a in aircraft_list:
            if a.aircraft_id == aircraft_id:
                a.status = "AOG"
        save_aircraft(aircraft_list)
        print_warning(f"Aircraft {aircraft_id} marked as AOG — excluded from scheduling!")
    else:
        from modules.aircraft_manager import _save_all as save_aircraft
        for a in aircraft_list:
            if a.aircraft_id == aircraft_id:
                a.status = "MAINTENANCE"
        save_aircraft(aircraft_list)

    logger.info(f"Maintenance {log_id} started for {aircraft_id}: {m_type}")
    print_success(f"Maintenance log {log_id} created for {aircraft_id}")
    pause()


# ── Complete Maintenance ──────────────────────────────────────────────────────

def complete_maintenance():
    section_header("🔧  Complete Maintenance Record")

    # Show in-progress
    in_progress = [m for m in _load_all() if m.status == "IN_PROGRESS"]
    if not in_progress:
        print_info("No in-progress maintenance records.")
        pause()
        return

    rows = [(m.log_id, m.aircraft_id, m.maintenance_type,
             format_datetime(m.start_time), m.technician_id)
            for m in in_progress]
    print_table("In-Progress Maintenance", [
        ("Log ID","cyan"), ("Aircraft","white"), ("Type","white"),
        ("Started","white"), ("Tech","dim")
    ], rows)

    log_id = input("\n  Log ID to complete: ").strip().upper()
    log = _find(log_id)
    if not log:
        print_error(f"Log {log_id} not found.")
        pause()
        return

    final_cost = input(f"  Final cost [current: ₹{log.cost}]: ").strip()
    if final_cost:
        log.cost = float(final_cost)

    add_parts = input("  Additional parts replaced: ").strip()
    if add_parts:
        log.parts_replaced = (log.parts_replaced + ", " + add_parts).strip(", ")

    now        = datetime.now().strftime(DATETIME_FORMAT)
    log.end_time = now
    log.status   = "COMPLETED"

    logs = _load_all()
    for i, m in enumerate(logs):
        if m.log_id == log_id:
            logs[i] = log
    _save_all(logs)

    # Restore aircraft status
    from modules.aircraft_manager import _load_all as load_aircraft, _save_all as save_aircraft
    aircraft_list = load_aircraft()
    for a in aircraft_list:
        if a.aircraft_id == log.aircraft_id:
            a.status = "AVAILABLE"
            a.last_maintenance = now.split(" ")[0]
    save_aircraft(aircraft_list)

    logger.info(f"Maintenance {log_id} completed. Cost: {log.cost}")
    print_success(f"Maintenance {log_id} completed. Aircraft restored to AVAILABLE.")
    pause()


# ── View Maintenance History ──────────────────────────────────────────────────

def view_maintenance_history():
    section_header("🔧  Maintenance History")
    aircraft_id = input("  Aircraft ID (blank for all): ").strip().upper()

    logs = _load_all()
    if aircraft_id:
        logs = [m for m in logs if m.aircraft_id == aircraft_id]

    if not logs:
        print_info("No maintenance records found.")
        pause()
        return

    rows = [(
        m.log_id,
        m.aircraft_id,
        m.maintenance_type,
        m.technician_id or "—",
        format_datetime(m.start_time),
        format_datetime(m.end_time) if m.end_time else "Ongoing",
        colored_status(m.status),
        format_currency(m.cost) if m.cost else "—",
    ) for m in sorted(logs, key=lambda x: x.start_time, reverse=True)]

    print_table("Maintenance Records", [
        ("Log ID","cyan"), ("Aircraft","white"), ("Type","white"),
        ("Tech","dim"), ("Started","white"), ("Ended","white"),
        ("Status","white"), ("Cost","green")
    ], rows)
    pause()


# ── Mark Aircraft AOG ─────────────────────────────────────────────────────────

def mark_aircraft_aog():
    section_header("🔧  Mark Aircraft AOG")
    aircraft_id = input("  Aircraft ID: ").strip().upper()

    console.print(f"\n  [bold red]WARNING: Marking {aircraft_id} as AOG will remove it from all scheduling![/bold red]")
    if not confirm_action():
        print_info("Aborted.")
        pause()
        return

    reason = input("  Reason for AOG: ").strip()
    tech   = input("  Technician ID: ").strip().upper()

    log_id = generate_maintenance_id()
    now    = datetime.now().strftime(DATETIME_FORMAT)
    log    = MaintenanceLog(
        log_id           = log_id,
        aircraft_id      = aircraft_id,
        maintenance_type = "AOG",
        technician_id    = tech,
        start_time       = now,
        description      = reason,
        status           = "IN_PROGRESS",
    )
    append_row(MAINTENANCE_CSV, log.to_csv_row(), FIELDNAMES)

    from modules.aircraft_manager import _load_all as load_aircraft, _save_all as save_aircraft
    aircraft_list = load_aircraft()
    for a in aircraft_list:
        if a.aircraft_id == aircraft_id:
            a.status = "AOG"
    save_aircraft(aircraft_list)

    logger.info(f"Aircraft {aircraft_id} marked AOG. Reason: {reason}")
    print_warning(f"Aircraft {aircraft_id} is now AOG — excluded from scheduling!")
    pause()


# ── Due Maintenance Alerts ────────────────────────────────────────────────────

def check_due_maintenance():
    section_header("🔧  Maintenance Due Alerts")
    from modules.aircraft_manager import _load_all as load_aircraft
    aircraft_list = load_aircraft()

    alerts = 0
    for a in aircraft_list:
        if not a.last_maintenance:
            print_warning(f"{a.aircraft_id} ({a.registration}): No maintenance on record! Inspect immediately.")
            alerts += 1
        else:
            try:
                last = datetime.strptime(a.last_maintenance, "%Y-%m-%d")
                days = (datetime.now() - last).days
                if days > 30:
                    print_warning(f"{a.aircraft_id} ({a.registration}): Last maintained {days} days ago!")
                    alerts += 1
            except Exception:
                pass

    if alerts == 0:
        print_success("All aircraft are within maintenance schedules.")
    pause()


# ── Menu ──────────────────────────────────────────────────────────────────────

def maintenance_menu():
    while True:
        console.clear()
        section_header("🔧  Aircraft Maintenance")
        console.print("""
  [bold cyan][1][/bold cyan] Log New Maintenance Event
  [bold cyan][2][/bold cyan] Complete Maintenance Record
  [bold cyan][3][/bold cyan] View Maintenance History
  [bold cyan][4][/bold cyan] Mark Aircraft AOG
  [bold cyan][5][/bold cyan] Check Maintenance Due Alerts
  [bold red][0][/bold red] Back to Main Menu
""")
        choice = input("  Select option: ").strip()
        if   choice == "1": log_maintenance()
        elif choice == "2": complete_maintenance()
        elif choice == "3": view_maintenance_history()
        elif choice == "4": mark_aircraft_aog()
        elif choice == "5": check_due_maintenance()
        elif choice == "0": break
