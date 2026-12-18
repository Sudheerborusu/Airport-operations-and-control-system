# =============================================================================
# modules/staff_manager.py — Ground Staff Assignment
# =============================================================================

import logging
from typing import List, Optional

from config.config import STAFF_CSV, STAFF_ROLES
from models.staff import Staff
from utils.csv_handler import read_all, write_all, append_row, find_by_id
from utils.id_generator import generate_staff_id
from utils.helper import (
    console, print_success, print_error, print_warning, print_info,
    section_header, colored_status, print_table, pause
)
from utils.validator import validate_phone, prompt_valid, prompt_choice

logger = logging.getLogger("airport")

FIELDNAMES = [
    "staff_id", "name", "role", "shift_start", "shift_end",
    "assigned_flight_id", "status", "phone", "employee_id", "notes"
]


def _load_all() -> List[Staff]:
    return [Staff.from_csv_row(r) for r in read_all(STAFF_CSV)]


def _save_all(staff: List[Staff]):
    write_all(STAFF_CSV, [s.to_csv_row() for s in staff], FIELDNAMES)


def _find(staff_id: str) -> Optional[Staff]:
    row = find_by_id(STAFF_CSV, "staff_id", staff_id)
    return Staff.from_csv_row(row) if row else None


# ── Add Staff ─────────────────────────────────────────────────────────────────

def add_staff():
    section_header("👷  Add Ground Staff")

    name       = input("  Full Name: ").strip()
    role       = prompt_choice("\n  Role: ", STAFF_ROLES)
    emp_id     = input("  Employee ID: ").strip().upper()
    phone      = input("  Phone Number: ").strip()
    shift_start= input("  Shift Start (HH:MM): ").strip()
    shift_end  = input("  Shift End (HH:MM): ").strip()
    notes      = input("  Notes (optional): ").strip()

    sid = generate_staff_id()
    staff = Staff(
        staff_id    = sid,
        name        = name,
        role        = role,
        shift_start = shift_start,
        shift_end   = shift_end,
        status      = "AVAILABLE",
        phone       = phone,
        employee_id = emp_id,
        notes       = notes,
    )
    append_row(STAFF_CSV, staff.to_csv_row(), FIELDNAMES)
    logger.info(f"Staff {sid} ({name}, {role}) added.")
    print_success(f"Staff {sid} ({name}) added as {role}")
    pause()


# ── View All Staff ────────────────────────────────────────────────────────────

def view_all_staff():
    section_header("👷  Ground Staff Directory")
    staff_list = _load_all()
    if not staff_list:
        print_info("No staff records found.")
        pause()
        return

    rows = [(
        s.staff_id,
        s.name,
        s.role,
        s.employee_id or "—",
        f"{s.shift_start}–{s.shift_end}",
        colored_status(s.status),
        s.assigned_flight_id or "—",
        s.phone or "—",
    ) for s in staff_list]

    print_table("Ground Staff", [
        ("ID","cyan"), ("Name","white"), ("Role","magenta"),
        ("Emp ID","dim"), ("Shift","white"), ("Status","white"),
        ("Flight","yellow"), ("Phone","dim")
    ], rows)
    pause()


# ── View Available Staff ──────────────────────────────────────────────────────

def view_available_staff():
    section_header("👷  Available Staff")
    available = [s for s in _load_all() if s.status == "AVAILABLE"]
    if not available:
        print_info("No staff currently available.")
        pause()
        return

    rows = [(s.staff_id, s.name, s.role, f"{s.shift_start}–{s.shift_end}", s.phone or "—")
            for s in available]
    print_table("Available Staff", [
        ("ID","cyan"), ("Name","white"), ("Role","magenta"),
        ("Shift","white"), ("Phone","dim")
    ], rows)
    pause()


# ── Assign Staff to Flight ────────────────────────────────────────────────────

def assign_staff_to_flight():
    section_header("👷  Assign Staff to Flight")

    flight_id = input("  Flight ID: ").strip().upper()
    from modules.flight_manager import _find as find_flight
    f = find_flight(flight_id)
    if not f:
        print_error(f"Flight {flight_id} not found.")
        pause()
        return

    available = [s for s in _load_all() if s.status == "AVAILABLE"]
    if not available:
        print_error("No available staff to assign.")
        pause()
        return

    rows = [(s.staff_id, s.name, s.role, f"{s.shift_start}–{s.shift_end}")
            for s in available]
    print_table("Available Staff", [
        ("ID","cyan"), ("Name","white"), ("Role","magenta"), ("Shift","white")
    ], rows)

    av_ids = [s.staff_id for s in available]
    staff_id = prompt_valid(
        "\n  Staff ID to assign: ",
        lambda v: v.upper() in av_ids,
        f"Choose from: {', '.join(av_ids)}"
    ).upper()

    # Update staff record
    staff_list = _load_all()
    for s in staff_list:
        if s.staff_id == staff_id:
            s.assigned_flight_id = flight_id
            s.status = "ASSIGNED"
    _save_all(staff_list)

    # Update flight record
    from modules.flight_manager import _load_all as fl_load, _save_all as fl_save
    flights = fl_load()
    for flt in flights:
        if flt.flight_id == flight_id:
            if staff_id not in flt.staff_assigned:
                flt.staff_assigned.append(staff_id)
    fl_save(flights)

    logger.info(f"Staff {staff_id} assigned to flight {flight_id}")
    print_success(f"Staff {staff_id} assigned to flight {flight_id}")
    pause()


# ── Unassign Staff ────────────────────────────────────────────────────────────

def unassign_staff():
    section_header("👷  Unassign Staff from Flight")
    staff_id = input("  Staff ID: ").strip().upper()
    s = _find(staff_id)
    if not s:
        print_error(f"Staff {staff_id} not found.")
        pause()
        return

    if not s.assigned_flight_id:
        print_info("This staff member is not assigned to any flight.")
        pause()
        return

    flight_id = s.assigned_flight_id

    # Update staff
    staff_list = _load_all()
    for st in staff_list:
        if st.staff_id == staff_id:
            st.assigned_flight_id = ""
            st.status = "AVAILABLE"
    _save_all(staff_list)

    # Update flight
    from modules.flight_manager import _load_all as fl_load, _save_all as fl_save
    flights = fl_load()
    for flt in flights:
        if flt.flight_id == flight_id and staff_id in flt.staff_assigned:
            flt.staff_assigned.remove(staff_id)
    fl_save(flights)

    logger.info(f"Staff {staff_id} unassigned from {flight_id}")
    print_success(f"Staff {staff_id} unassigned and now AVAILABLE")
    pause()


# ── Update Staff Status ───────────────────────────────────────────────────────

def update_staff_status():
    section_header("👷  Update Staff Status")
    staff_id = input("  Staff ID: ").strip().upper()
    s = _find(staff_id)
    if not s:
        print_error(f"Staff {staff_id} not found.")
        pause()
        return

    console.print(f"\n  Current: {colored_status(s.status)}")
    new_status = prompt_choice("  New status: ", ["AVAILABLE", "ASSIGNED", "OFF_DUTY", "ON_LEAVE"])

    staff_list = _load_all()
    for st in staff_list:
        if st.staff_id == staff_id:
            st.status = new_status
    _save_all(staff_list)
    print_success(f"Staff {staff_id} status → {new_status}")
    pause()


# ── Staff by Role ─────────────────────────────────────────────────────────────

def view_staff_by_role():
    section_header("👷  Staff by Role")
    role = prompt_choice("  Select role: ", STAFF_ROLES)
    staff_list = [s for s in _load_all() if s.role == role]
    if not staff_list:
        print_info(f"No staff with role {role}.")
        pause()
        return

    rows = [(s.staff_id, s.name, f"{s.shift_start}–{s.shift_end}",
             colored_status(s.status), s.assigned_flight_id or "—")
            for s in staff_list]
    print_table(f"{role} Staff", [
        ("ID","cyan"), ("Name","white"), ("Shift","white"),
        ("Status","white"), ("Flight","yellow")
    ], rows)
    pause()


# ── Menu ──────────────────────────────────────────────────────────────────────

def staff_menu():
    while True:
        console.clear()
        section_header("👷  Ground Staff Management")
        console.print("""
  [bold cyan][1][/bold cyan] Add Ground Staff
  [bold cyan][2][/bold cyan] View All Staff
  [bold cyan][3][/bold cyan] View Available Staff
  [bold cyan][4][/bold cyan] Assign Staff to Flight
  [bold cyan][5][/bold cyan] Unassign Staff from Flight
  [bold cyan][6][/bold cyan] Update Staff Status
  [bold cyan][7][/bold cyan] View Staff by Role
  [bold red][0][/bold red] Back to Main Menu
""")
        choice = input("  Select option: ").strip()
        if   choice == "1": add_staff()
        elif choice == "2": view_all_staff()
        elif choice == "3": view_available_staff()
        elif choice == "4": assign_staff_to_flight()
        elif choice == "5": unassign_staff()
        elif choice == "6": update_staff_status()
        elif choice == "7": view_staff_by_role()
        elif choice == "0": break
